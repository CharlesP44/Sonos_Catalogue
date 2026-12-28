"""Lancer une musique : liste entiere, choix qui s'enchainent, enceinte qui ne demarre pas."""

import asyncio
import json
from pathlib import Path
import re
from types import SimpleNamespace

from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.aiohttp_client import async_get_clientsession
import pytest
from soco.exceptions import SoCoUPnPException

from custom_components.sonos_catalogue import player
from custom_components.sonos_catalogue.actions import LAUNCHER, Launcher
from custom_components.sonos_catalogue.catalogue import APPLE, RADIO, Catalogue
from custom_components.sonos_catalogue.const import DOMAIN
from custom_components.sonos_catalogue.logos import LOGOS, fetch_logos

from .test_services import add_speaker, ask

FOLDER = Path(player.__file__).parent


class Tracks(list):
    total_matches = 0


class Speaker:
    """Une enceinte qui repond comme Sonos."""

    def __init__(self):
        self.uid = "RINCON_TEST"
        self.queue = []
        self.playing = None
        self.shuffle = False
        self.is_coordinator = True
        self.is_visible = True
        self.group = SimpleNamespace(coordinator=self, members=[self])
        self.avTransport = self
        self.refuses_lists = False
        self.sleepy = 0  # nombre de demarrages rates
        self.orders = []

    @property
    def queue_size(self):
        return len(self.queue)

    def clear_queue(self):
        self.queue = []
        self.playing = None

    def AddURIToQueue(self, args, timeout=None):  # noqa: N802 - nom impose par Sonos
        values = dict(args)
        self.orders.append(values["EnqueuedURI"])
        if self.refuses_lists:
            raise SoCoUPnPException("refus", "800", "")
        found = [f"x-sonos-http:song%3a{n}.mp4?sid=204" for n in range(30)]
        at = values["DesiredFirstTrackNumberEnqueued"] - 1
        self.queue[at:at] = found
        return {"NumTracksAdded": str(len(found))}

    def AddMultipleURIsToQueue(self, args):  # noqa: N802
        self.queue += dict(args)["EnqueuedURIs"].split()

    def SetAVTransportURI(self, args):  # noqa: N802
        self.source = dict(args)["CurrentURI"]

    def GetMediaInfo(self, args):  # noqa: N802
        return {"CurrentURI": self.source}

    def get_queue(self, start, count):
        found = Tracks(
            SimpleNamespace(resources=[SimpleNamespace(uri=u)]) for u in self.queue[start:][:count]
        )
        found.total_matches = len(self.queue)
        return found

    def play_from_queue(self, index):
        self.source = "x-rincon-queue:"
        self.playing = self.queue[index]

    def play_uri(self, uri, meta=""):
        self.source = uri
        self.play()

    def play(self):
        if self.sleepy:
            self.sleepy -= 1
        else:
            self.playing = self.source

    def get_current_transport_info(self):
        return {"current_transport_state": "PLAYING" if self.playing else "STOPPED"}


@pytest.fixture
def speaker(monkeypatch):
    found = Speaker()
    monkeypatch.setattr(player, "connect", lambda ips: [found])
    monkeypatch.setattr(player, "CHECK_EVERY", 0.001)
    return found


@pytest.fixture
async def room(hass, sonos, ready, speaker):
    """Une enceinte, et Apple Music parmi les services."""
    sonos.services.append(APPLE)
    await ready.runtime_data.async_refresh()
    return add_speaker(hass, ready)


async def play(hass, room, name="playlist:pl.1", **fields):
    await hass.services.async_call(
        DOMAIN,
        "play",
        {"entity_id": room, "type": "playlist", "id": name, "service": APPLE, **fields},
        blocking=True,
    )


async def test_whole_playlist_in_one_order(hass, room, speaker):
    await play(hass, room)
    assert len(speaker.orders) == 1
    assert speaker.orders[0].startswith("x-rincon-cpcontainer:1006206cplaylist%3apl.1?sid=")
    assert speaker.playing == speaker.queue[0]
    assert not speaker.shuffle


async def test_shuffle_uses_the_speaker(hass, room, speaker):
    await play(hass, room, shuffle=True)
    assert speaker.shuffle
    assert speaker.playing in speaker.queue


async def test_start_at_the_chosen_track(hass, room, speaker, hass_ws_client):
    answer = await ask(
        hass,
        hass_ws_client,
        "lire",
        enceintes=[room],
        service=APPLE,
        element={"type": "playlist", "id": "playlist:pl.1"},
        debut="song:2",
    )
    assert answer["result"] == {"titres": 30}
    assert speaker.playing == speaker.queue[2]  # et non song:20


async def test_refused_list_goes_one_by_one(hass, room, speaker, monkeypatch):
    speaker.refuses_lists = True

    async def pages(self, kind, object_id, offset, count):
        ids = range(offset, min(offset + count, 120))
        return [{"id": f"song:{n}", "titre": str(n)} for n in ids], offset + len(ids), 120

    monkeypatch.setattr(Catalogue, "tracks_page", pages)
    await play(hass, room)
    assert speaker.playing == speaker.queue[0]
    await hass.async_block_till_done(wait_background_tasks=True)
    assert len(speaker.queue) == 120


async def test_new_choice_replaces_a_slow_one(hass, room, speaker, monkeypatch):
    """Pendant un chargement lent, un nouveau choix passe devant."""
    speaker.refuses_lists = True
    reading = asyncio.Event()
    resume = asyncio.Event()

    async def pages(self, kind, object_id, offset, count):
        if offset:
            reading.set()
            await resume.wait()
        ids = range(offset, offset + count)
        return [{"id": f"song:{object_id[-1]}{n}", "titre": ""} for n in ids], offset + count, 500

    monkeypatch.setattr(Catalogue, "tracks_page", pages)
    await play(hass, room, "playlist:pl.1")
    await asyncio.wait_for(reading.wait(), 5)
    speaker.refuses_lists = False
    second = hass.async_create_task(play(hass, room, "playlist:pl.2"))
    await asyncio.sleep(0.01)
    third = hass.async_create_task(play(hass, room, "playlist:pl.3"))
    await asyncio.sleep(0.01)
    resume.set()
    await asyncio.wait_for(asyncio.gather(second, third), 5)
    await hass.async_block_till_done(wait_background_tasks=True)
    assert "pl.3" in speaker.orders[-1]
    assert not any("pl.2" in order for order in speaker.orders)
    assert len(speaker.queue) == 30


async def test_rooms_do_not_wait_for_each_other(hass):
    """Une enceinte lente ne bloque pas les autres."""
    launcher = Launcher(hass)
    kitchen = launcher._claim(["1"])
    free = await launcher._take(["1"])
    office = launcher._claim(["2"])
    (await asyncio.wait_for(launcher._take(["2"]), 1))()
    assert not kitchen()
    assert not office()
    launcher._claim(["1", "2"])
    assert kitchen()
    assert office()
    free()


async def test_station_is_started_again(hass, room, speaker):
    speaker.sleepy = 1
    await play(hass, room, "sonos:1", type="station", service=RADIO)
    assert speaker.playing.startswith("x-sonosapi-radio:sonos%3a1?")


async def test_silent_speaker_is_reported(hass, room, speaker):
    speaker.sleepy = 9
    with pytest.raises(HomeAssistantError) as caught:
        await play(hass, room, "sonos:1", type="station", service=RADIO)
    assert caught.value.translation_key == "not_started"


async def test_add_keeps_the_music(hass, room, speaker, hass_ws_client):
    await play(hass, room)
    before = speaker.playing
    speaker.get_current_track_info = lambda: {"playlist_position": "1"}
    answer = await ask(
        hass,
        hass_ws_client,
        "lire",
        enceintes=[room],
        service=APPLE,
        element={"type": "album", "id": "album:9"},
        mode="ajouter",
    )
    assert answer["result"] == {"titres": 30}
    assert len(speaker.queue) == 60
    assert speaker.playing == before


async def test_old_action_names(hass, room, speaker):
    """Les automatisations d'avant la version 1.1 marchent toujours."""
    await hass.services.async_call(
        DOMAIN,
        "lire",
        {
            "entity_id": room,
            "type": "playlist",
            "identifiant": "playlist:pl.7",
            "source": APPLE,
            "titre": "Matin",
            "aleatoire": True,
        },
        blocking=True,
    )
    assert "pl.7" in speaker.orders[0]
    assert speaker.shuffle


async def test_translated_errors_reach_the_card(hass, ready, hass_ws_client):
    answer = await ask(hass, hass_ws_client, "file", enceinte="media_player.absente")
    assert answer["error"]["translation_key"] == "unknown_speaker"
    assert answer["error"]["message"] == "Unknown Sonos speaker: media_player.absente"


async def test_pages_are_kept(hass, ready, sonos, hass_ws_client):
    fields = {"genre": "playlist", "objet": "p1"}
    first = await ask(hass, hass_ws_client, "contenu", **fields)
    sonos.amazon_down = True
    assert (await ask(hass, hass_ws_client, "contenu", **fields))["result"] == first["result"]


async def test_long_playlists_are_complete_and_ordered():
    class Site:
        async def get(self, path):
            offset, count = (int(re.search(rf"{key}=(\d+)", path)[1]) for key in ("offset", "count"))
            await asyncio.sleep(0.01 if offset < 200 else 0)
            return {"total": 230, "items": list(range(offset, min(offset + count, 230)))}

    link = {"integration-id": APPLE, "service-id": 1, "account-id": 1}
    items = await Catalogue(Site(), "h", link)._resources("playlists", "p")
    assert items == list(range(230))


def paths(value, prefix=""):
    if isinstance(value, dict):
        return {p for k, v in value.items() for p in paths(v, f"{prefix}.{k}")}
    return {prefix + "".join(sorted(re.findall(r"\{\w+\}", value)))}


def test_languages_are_complete():
    known = {
        f.stem: paths(json.loads(f.read_text(encoding="utf-8"))) for f in (FOLDER / "translations").iterdir()
    }
    assert set(known) == {"en", "fr", "es", "it"}
    assert all(found == known["en"] for found in known.values())


def test_card_texts():
    """Chaque texte des cartes existe dans chaque langue, avec les memes trous."""
    texts = (FOLDER / "frontend/sonos-catalogue-i18n.js").read_text(encoding="utf-8")
    known = json.loads(texts.split("const TEXTS = ", 1)[1].split("\n};", 1)[0] + "\n}")
    assert known["fr"].keys() == known["es"].keys() == known["it"].keys()
    for language in known.values():
        for key, value in language.items():
            assert sorted(re.findall(r"\{\w+\}", key)) == sorted(re.findall(r"\{\w+\}", value)), key
    for name in ("sonos-catalogue-card.js", "sonos-catalogue-lecteur.js"):
        card = (FOLDER / "frontend" / name).read_text(encoding="utf-8")
        assert 'from "./sonos-catalogue-i18n.js";' in card  # meme dossier, donc meme empreinte
        used = {json.loads(f'"{t}"') for t in re.findall(r'\btr\("((?:[^"\\]|\\.)*)"', card)}
        assert used <= known["fr"].keys()


async def test_logos(hass, ready, hass_ws_client):
    services = (await ask(hass, hass_ws_client, "accueil"))["result"]["services"]
    assert [s["logo"] for s in services] == ["https://example.com/amazon.png", ""]


async def test_logo_list(hass, aioclient_mock):
    site = "https://integration-image-assets.ws.sonos.com"
    aioclient_mock.get(
        LOGOS,
        text=f"""<service id="1"><image placement="square:small">{site}/{APPLE}/a/x-40.png</image>
<image lastModified="1" placement="square:large">{site}/{APPLE}/a/x%20y-200x200--generated.png</image></service>
<service id="2"><image placement="square:large">https://elsewhere.example/{RADIO}/a.png</image></service>""",
    )
    http = async_get_clientsession(hass)
    assert await fetch_logos(http) == {APPLE: f"{site}/{APPLE}/a/x%20y-200x200--generated.png"}
    aioclient_mock.clear_requests()
    aioclient_mock.get(LOGOS, exc=TimeoutError)
    assert await fetch_logos(http) == {}


@pytest.fixture
def copies(monkeypatch, speaker):
    """Une playlist vide pour Sonos, et d'autres exemplaires trouves par la recherche."""
    found = {"sizes": {"vide": 0, "petit": 12, "grand": 40, "autre": 90}, "searches": 0}
    accept = speaker.AddURIToQueue

    def add(args, timeout=None):
        if "vide" in dict(args)["EnqueuedURI"]:
            speaker.orders.append(dict(args)["EnqueuedURI"])
            raise SoCoUPnPException("vide", "800", "")
        return accept(args, timeout)

    async def pages(self, kind, object_id, offset, count):
        total = found["sizes"][object_id]
        ids = range(offset, min(offset + count, total))
        return [{"id": f"song:{n}", "titre": str(n)} for n in ids], offset + len(ids), total

    async def tracks(self, kind, object_id):
        return [{"id": f"song:{n}", "titre": str(n)} for n in range(found["sizes"][object_id])]

    async def search(self, query):
        found["searches"] += 1
        names = {"vide": "Lounge", "petit": "Lounge", "grand": "lounge ", "autre": "Lounge 2"}
        items = [{"type": "playlist", "id": key, "titre": name} for key, name in names.items()]
        return [{"titre": "Playlists", "items": items}]

    monkeypatch.setattr(speaker, "AddURIToQueue", add)
    monkeypatch.setattr(Catalogue, "tracks_page", pages)
    monkeypatch.setattr(Catalogue, "tracks", tracks)
    monkeypatch.setattr(Catalogue, "search", search)
    return found


async def test_empty_playlist_uses_the_fullest_copy(hass, room, speaker, copies):
    await play(hass, room, "vide", title="Lounge")
    assert [order.split("?")[0][-5:] for order in speaker.orders] == ["cvide", "grand"]
    assert speaker.playing == speaker.queue[0]


async def test_full_playlist_does_not_search(hass, room, speaker, copies):
    await play(hass, room, "petit", title="Lounge")
    assert copies["searches"] == 0


@pytest.mark.parametrize("title", ["Lounge", "", "Inconnue"])
async def test_no_full_copy(hass, room, speaker, copies, title):
    copies["sizes"] = dict.fromkeys(copies["sizes"], 0)
    with pytest.raises(HomeAssistantError) as caught:
        await play(hass, room, "vide", title=title)
    assert caught.value.translation_key == "nothing_to_play"


async def test_empty_playlist_added_to_the_queue(hass, room, speaker, copies, hass_ws_client):
    speaker.source = "x-rincon-queue:"
    answer = await ask(
        hass,
        hass_ws_client,
        "lire",
        enceintes=[room],
        service=APPLE,
        element={"type": "playlist", "id": "vide", "titre": "Lounge"},
        mode="ajouter",
    )
    assert answer["result"] == {"titres": 40}


async def test_newer_choice_wins_over_a_copy(hass, room, speaker, copies, monkeypatch):
    """Un autre choix fait pendant la recherche n'est pas remplace par l'exemplaire trouve."""
    searching, resume = asyncio.Event(), asyncio.Event()
    search = Catalogue.search

    async def slow(self, query):
        searching.set()
        await resume.wait()
        return await search(self, query)

    monkeypatch.setattr(Catalogue, "search", slow)
    first = hass.async_create_task(play(hass, room, "vide", title="Lounge"))
    await searching.wait()
    second = hass.async_create_task(play(hass, room, "petit"))
    for _ in range(100):  # laisser le second choix s'enregistrer
        await asyncio.sleep(0)
    assert hass.data[LAUNCHER]._count == 2
    resume.set()
    await asyncio.gather(first, second)
    assert not any("grand" in order for order in speaker.orders)
    assert "petit" in speaker.orders[-1]
