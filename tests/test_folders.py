"""Services ranges en dossiers : Calm Radio et ses stations, YouSee et ses playlists."""

from __future__ import annotations

from unittest.mock import Mock, patch

import pytest

from custom_components.sonos_catalogue import player
from custom_components.sonos_catalogue.catalogue import CALM, RADIO, YOUSEE, Catalogue, account_items
from custom_components.sonos_catalogue.const import DOMAIN
from custom_components.sonos_catalogue.session import SonosError


def folder(object_id: str, title: str) -> dict:
    return {
        "type": "ITEM_AUDIO",
        "title": title,
        "actions": ["ACTION_FAVORITES"],
        "resource": {"type": "CONTAINER", "id": {"objectId": object_id.replace(":", "%3A")}},
    }


def station(number: int, title: str) -> dict:
    return {
        "type": "ITEM_STATION",
        "title": title,
        "actions": ["ACTION_PLAY", "ACTION_FAVORITES"],
        "resource": {"type": "STREAM", "id": {"objectId": f"stream%3A{number}"}},
    }


CONTENT = {
    "genre:12": [folder("category:12:24", "Jazz"), folder("category:12:2", "Acoustic")],
    "genre:16": [],
    "lastPlayed": [station(3, "SOLO PIANO")],
    "category:12:24": [station(706, "LIGHT JAZZ PIANO"), station(3, "SOLO PIANO")],
    "category:12:2": [station(1534, "ENDLESS PIANO"), station(9, "PIANO"), station(1450, "DEVOCIÓN")],
}


class Site:
    """Repond comme play.sonos.com, et compte les lectures."""

    def __init__(self) -> None:
        self.down: set[str] = set()
        self.read: list[str] = []

    async def get(self, path: str) -> dict:
        if "/root/browse" in path:
            genres = [
                folder("genre:12", "EASY LISTENING"),
                folder("genre:16", "NATURE"),
                folder("lastPlayed", "Last Played"),
            ]
            return {"sections": {"items": [{"items": genres}]}}
        name = path.split("/containers/")[1].split("/")[0].replace("%3A", ":")
        self.read.append(name)
        if name in self.down:
            raise SonosError("HTTP 500")
        # Un dossier vide n'a pas de liste du tout.
        return {"total": len(CONTENT[name]), "items": CONTENT[name]} if CONTENT[name] else {"items": None}


@pytest.fixture
def site() -> Site:
    return Site()


@pytest.fixture
def calm(site: Site) -> Catalogue:
    return Catalogue(site, "h", {"integration-id": CALM, "service-id": 36871, "account-id": 10})


def titles(rows: list[dict]) -> dict[str, list[str]]:
    return {row["titre"]: [item["titre"] for item in row["items"]] for row in rows}


async def test_home_shows_one_row_per_folder(calm):
    home = await calm.home()
    assert titles(home) == {"EASY LISTENING": ["Jazz", "Acoustic"], "Last Played": ["SOLO PIANO"]}
    assert [item["type"] for row in home for item in row["items"]] == ["dossier", "dossier", "station"]


async def test_a_folder_opens(calm):
    page = await calm.browse("dossier", "category:12:24")
    assert page["titres"] == []
    assert titles(page["rangees"]) == {"Stations": ["LIGHT JAZZ PIANO", "SOLO PIANO"]}
    assert page["rangees"][0]["items"][0]["id"] == "stream:706"
    assert (await calm.browse("dossier", "genre:16"))["rangees"] == []


async def test_search_in_the_folders(calm, site):
    # Le nom exact d'abord, et une station presente deux fois n'est montree qu'une fois.
    assert titles(await calm.search("piano")) == {
        "Stations": ["PIANO", "SOLO PIANO", "LIGHT JAZZ PIANO", "ENDLESS PIANO"]
    }
    count = len(site.read)
    assert titles(await calm.search("Jazz")) == {"Stations": ["LIGHT JAZZ PIANO"], "Categories": ["Jazz"]}
    assert titles(await calm.search("devocion")) == {"Stations": ["DEVOCIÓN"]}
    assert await calm.search("rock") == []
    assert len(site.read) == count  # la liste est gardee


async def test_a_broken_folder_does_not_hide_the_others(calm, site):
    site.down = {"lastPlayed", "category:12:2"}
    assert titles(await calm.home()) == {"EASY LISTENING": ["Jazz", "Acoustic"]}
    assert titles(await calm.search("solo")) == {"Stations": ["SOLO PIANO"]}
    site.down = set()
    assert await calm.search("endless") == []
    with patch("custom_components.sonos_catalogue.catalogue.monotonic", return_value=calm._content[0] + 1):
        assert titles(await calm.search("endless")) == {"Stations": ["ENDLESS PIANO"]}


async def test_everything_broken_is_an_error(calm, site):
    site.down = set(CONTENT)
    with pytest.raises(SonosError):
        await calm.home()


async def test_history_uses_the_catalogue(calm, site):
    """Sonos garde le premier nom et la premiere pochette recus, meme faux."""
    where = {"serviceId": "36871", "accountId": "10"}
    history = [
        {"type": "STREAM", "name": "wrong", "id": {"objectId": "stream%3A706", **where}},
        {"type": "STREAM", "name": "gone", "id": {"objectId": "stream%3A5", **where}},
    ]

    async def account_list(name: str, count: int) -> list[dict]:
        return history

    good = station(706, "LIGHT JAZZ PIANO") | {"images": {"tile1x1": "https://a/706.png"}}
    with (
        patch.object(calm, "account_list", account_list),
        patch.dict(CONTENT, {"category:12:24": [good]}),
    ):
        assert [i["titre"] for i in await account_items({CALM: calm}, "history", 9)] == ["wrong", "gone"]
        assert calm.to_prepare
        await calm.prepare_search()
        assert not calm.to_prepare
        found = await account_items({CALM: calm}, "history", 9)
    assert [(i["titre"], i["image"]) for i in found] == [
        ("LIGHT JAZZ PIANO", "https://a/706.png"),
        ("gone", ""),
    ]


async def test_card_and_action(hass, hass_ws_client, sonos, entry):
    """La carte ouvre un dossier ; play_station ne confond pas un dossier avec une station."""
    sonos.services = [RADIO, CALM]
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    calm = entry.runtime_data.services[CALM]
    site = Site()
    client = await hass_ws_client(hass)
    played = []

    async def fake_play(hass, entity_ids, element, mode, *args, service, **kwargs):
        played.append((service, element["type"], element["id"]))
        return 1

    with (
        patch.object(calm, "session", site),
        patch("custom_components.sonos_catalogue.actions.async_play", fake_play),
    ):
        await client.send_json_auto_id(
            {"type": f"{DOMAIN}/contenu", "service": CALM, "genre": "dossier", "objet": "category:12:24"}
        )
        answer = await client.receive_json()
        assert answer["result"]["rangees"][0]["grille"] is True
        await client.send_json_auto_id({"type": f"{DOMAIN}/decouvrir", "service": CALM})
        assert (await client.receive_json())["success"]
        await hass.async_block_till_done(wait_background_tasks=True)
        count = len(site.read)  # les dossiers sont lus d'avance
        assert titles(await calm.search("endless")) == {"Stations": ["ENDLESS PIANO"]}
        assert len(site.read) == count
        await hass.services.async_call(
            DOMAIN, "play_station", {"entity_id": "media_player.a", "station": "jazz"}, blocking=True
        )
    assert played == [(CALM, "station", "stream:706")]


class Yousee:
    """Comme YouSee : identifiants avec un "@", et longues listes sans total."""

    size = 45

    def item(self, kind: str, number: int) -> dict:
        return {
            "type": f"ITEM_{kind}",
            "title": f"{kind} {number}",
            "actions": ["ACTION_PLAY", "ACTION_FAVORITES"],
            "resource": {"type": kind, "id": {"objectId": f"{kind.lower()}%40{number}"}},
        }

    async def get(self, path: str) -> dict:
        if "/root/browse" in path:
            return {"sections": {"items": [{"items": [folder("top@1", "My music")]}]}}
        if "/containers/top%401/" in path:
            return {"total": 1, "items": [folder("playlists", "Playlists")]}
        if "/search?" in path:
            album = {"type": "ALBUM", "name": "A", "id": {"objectId": "a@1"}, "summary": {"content": "Band"}}
            track = {"type": "TRACK", "name": "T", "id": {"objectId": "t@1"}}
            return {
                "resourceOrder": ["TRACKS", "ALBUMS"],
                "TRACKS": {"resources": [track]},
                "ALBUMS": {"resources": [album]},
            }
        # Vingt elements par page au plus, meme si on en demande davantage.
        start = int(path.split("offset=")[1].split("&")[0])
        kind = "PLAYLIST" if "/containers/playlists/" in path else "TRACK"
        found = [self.item(kind, n) for n in range(start, min(start + 20, self.size))]
        return {"items": found} | ({"nextUri": "https://next"} if start + 20 < self.size else {})


@pytest.fixture
def yousee() -> Catalogue:
    return Catalogue(Yousee(), "h", {"integration-id": YOUSEE, "service-id": 12807, "account-id": 4})


async def test_yousee_home_folders_and_search(yousee):
    assert titles(await yousee.home()) == {"My music": ["Playlists"]}
    rows = (await yousee.browse("dossier", "playlists"))["rangees"]
    assert [(row["titre"], len(row["items"])) for row in rows] == [("Playlists", 45)]
    assert len(await yousee.own_playlists()) == 45
    found = await yousee.search("love")
    assert [(r["titre"], r["items"][0]["id"], r["items"][0]["artiste"]) for r in found] == [
        ("Tracks", "t@1", ""),
        ("Albums", "a@1", "Band"),
    ]


async def test_yousee_tracks_without_a_total(yousee):
    assert len(await yousee.tracks("playlist", "playlist@1")) == 45
    offset, total, count = 0, 1, 0
    while offset < total:
        page, offset, total = await yousee.tracks_page("playlist", "playlist@1", offset, 50)
        count += len(page)
    assert (count, offset, total) == (45, 45, 45)


def test_yousee_address(yousee):
    """Adresses relevees sur une enceinte."""
    track = "catalog:track@~yousee.catalog/tracks/89683893"
    uri = player.track_uri(track, yousee.link)
    assert uri == (
        "x-sonos-http:catalog%3atrack%40%7eyousee.catalog%2ftracks%2f89683893.mp4?sid=50&flags=8232&sn=4"
    )
    assert player.parse_uri(uri) == (track, 50)


def test_yousee_playlist_in_one_order(yousee):
    leader = Mock()
    leader.avTransport.AddURIToQueue.return_value = {"NumTracksAdded": "182"}
    playlist = {"type": "playlist", "id": "user:playlist@#user/playlists/1", "titre": "P"}
    assert player.add_container(leader, playlist, yousee.link, 1) == 182
    order = dict(leader.avTransport.AddURIToQueue.call_args.args[0])
    assert order["EnqueuedURI"] == (
        "x-rincon-cpcontainer:00060000user%3aplaylist%40%23user%2fplaylists%2f1?sid=50&flags=0&sn=4"
    )


@pytest.mark.parametrize("page", [True, False])
async def test_yousee_artwork(yousee, page):
    """La page du titre, sinon la recherche, et seulement pour ce titre."""
    images = {"images": {"tile1x1": "https://a/1.png"}}
    track = {"type": "TRACK", "name": "T", "id": {"objectId": "t%401"}, **images}

    async def get(path: str) -> dict:
        if "/nowplaying" in path:
            if page:
                return {"item": {"type": "ITEM_TRACK", "title": "T", "resource": track, **images}}
            raise SonosError("no page")
        return {"resourceOrder": ["TRACKS"], "TRACKS": {"resources": [track]}}

    with patch.object(yousee.session, "get", get):
        assert await yousee.artwork("t@1", "T Band") == "https://a/1.png"
        if not page:
            assert await yousee.artwork("t@2", "T Band") == ""
            assert await yousee.artwork("t@1", "") == ""
