"""Le diagnostic ne doit rien laisser sortir de personnel."""

import base64
import json
from pathlib import Path
import re

from homeassistant.helpers import device_registry as dr, entity_registry as er
from homeassistant.setup import async_setup_component

from custom_components.sonos_catalogue import const
from custom_components.sonos_catalogue.report import FILE, HIDDEN, URL, shape
from custom_components.sonos_catalogue.session import SonosError

from .test_services import add_speaker

HOUSEHOLD = "Sonos_MaisonPrivee.abc123"
PRIVATE = (
    "test@example.com",
    "secret",
    "MaisonPrivee",
    "marie.dupont",
    "dupont",
    "987654321",
    "555666777",
    "jeton-tres-long",
    "Playlist de Marie",
    "Marie",
    "6si7Zz",
    "pochette",
    "autre@exemple.fr",
    "Cuisine",
    "cuisine",
    "192.0.2.1",
    "RINCON",
)


def item(kind="PLAYLIST"):
    inside = {
        "containerId": "spotify:user:marie.dupont:playlist:6si7Zz",
        "containerName": "Playlist de Marie",
    }
    return {
        "type": f"ITEM_{kind}",
        "title": "Playlist de Marie",
        "images": {"tile1x1": "https://cdn.example.com/pochette-marie.jpg"},
        "resource": {
            "type": kind,
            "id": {"objectId": "spotify%3Aplaylist%3A6si7Zz", "accountId": "987654321"},
            "defaults": base64.urlsafe_b64encode(json.dumps(inside).encode()).decode().rstrip("="),
        },
        "marie.dupont": {"autre@exemple.fr": 1},
    }


def private_site(sonos):
    asked = []

    async def get(path):
        asked.append(path)
        if path.endswith("/households"):
            return {"households": [{"id": HOUSEHOLD, "ownerLuid": "555666777", "name": "Marie"}]}
        if path.endswith("/registrations"):
            return [
                {
                    "integration-id": key,
                    "service-id": str(256 * number + 7),
                    "account-id": "987654321",
                    "username": "marie.dupont",
                }
                for number, key in ((201, "com.amazonmusic.sonos"), (300, "com.inconnu.sonos"))
            ]
        if "/services/76807/" in path and "/search" in path:
            raise SonosError("refused for marie.dupont at autre@exemple.fr")
        if "browse" in path:
            return {"sections": {"items": [{"title": "Marie", "items": [item(), item(), item("ALBUM")]}]}}
        return {}

    sonos.get = get
    sonos.export = lambda: {"cookies": {"session": "jeton-tres-long"}, "fin": None}
    return asked


async def download(hass_client, hass_client_no_auth, entry):
    """Suivre le vrai chemin : Configurer, Diagnostic, puis le lien, ouvert sans autre identification."""
    client = await hass_client()
    flow = "/api/config/config_entries/options/flow"
    step = await (await client.post(flow, json={"handler": entry.entry_id})).json()
    place = f"{flow}/{step['flow_id']}"
    step = await (await client.post(place, json={"next_step_id": "diagnostics"})).json()
    link = re.fullmatch(r'<a href="([^"]+)" target="_blank">.+</a>', step["description_placeholders"]["link"])
    answer = await (await hass_client_no_auth()).get(link[1])
    assert answer.status == 200
    assert FILE in answer.headers["Content-Disposition"]
    step = await (await client.post(place, json={})).json()
    assert step["type"] == "create_entry"
    return await answer.json()


async def test_file_protected(hass, hass_client, hass_client_no_auth, hass_admin_user, ready):
    assert (await (await hass_client_no_auth()).get(URL)).status == 401
    client = await hass_client()
    hass_admin_user.groups = []
    assert (await client.get(URL)).status == 403


async def test_only_this_integration(hass, hass_client, hass_client_no_auth, sonos, ready):
    """Ni la liste des integrations, ni le bouton de Home Assistant qui l'ajoute."""
    found = await download(hass_client, hass_client_no_auth, ready)
    assert set(found) == {
        "version", "home_assistant", "state", "password_kept", "chosen_services", "offered_services",
        "speakers", "connected", "session_end", "history", "active_services", "answers",
    }  # fmt: skip
    assert await async_setup_component(hass, "diagnostics", {})
    await hass.async_block_till_done()
    assert (await (await hass_client()).get(f"/api/diagnostics/config_entry/{ready.entry_id}")).status == 404
    assert ready.options == {}


async def test_nothing_private(hass, hass_client, hass_client_no_auth, sonos, ready):
    asked = private_site(sonos)
    device = er.async_get(hass).async_get(add_speaker(hass, ready)).device_id
    dr.async_get(hass).async_update_device(device, model="Era 100", sw_version="90.1")
    ready.runtime_data.stats["derniere_erreur"] = "failed for test@example.com with jeton-tres-long"
    found = await download(hass_client, hass_client_no_auth, ready)
    text = json.dumps(found, ensure_ascii=False)
    assert [p for p in PRIVATE if p in text] == []

    assert found["speakers"] == [{"model": "Era 100", "software": "90.1"}]
    services = found["answers"]["systems"][0]["services"]
    assert [(s["service"], s["speaker_service_id"], s["supported"]) for s in services] == [
        ("com.amazonmusic.sonos", 201, True),
        ("com.inconnu.sonos", 300, False),
    ]
    assert services[1]["answers"]["search"] == {"error": f"refused for {HIDDEN} at {HIDDEN}"}
    row = services[1]["answers"]["home"]["structure"]["sections"]["items"]["items"][0]
    assert row["title"] == "text"
    assert row["items"]["count"] == 3
    playlist, album = row["items"]["items"]
    assert (playlist["type"], album["type"]) == ("ITEM_PLAYLIST", "ITEM_ALBUM")
    assert playlist["images"] == {"tile1x1": "url"}
    assert playlist["resource"]["id"] == {"objectId": "id: spotify:playlist:x", "accountId": "text"}
    assert playlist["resource"]["defaults"]["decoded"]["containerId"] == "id: spotify:user:x.x:playlist:x"
    assert playlist[HIDDEN] == {HIDDEN: "int"}
    assert len(asked) == len(set(asked)) == 11  # dont la recherche generale, un album et une playlist


async def test_site_down(hass, hass_client, hass_client_no_auth, sonos, ready):
    sonos.site_down = True
    found = await download(hass_client, hass_client_no_auth, ready)
    assert found["answers"] == {"households": {"error": "Sonos unreachable"}, "systems": []}


async def test_not_loaded(hass, hass_client, hass_client_no_auth, sonos, entry):
    """Le diagnostic sert surtout quand rien ne demarre."""
    sonos.site_down = True
    assert await async_setup_component(hass, "sonos_catalogue", {})
    await hass.async_block_till_done()
    found = await download(hass_client, hass_client_no_auth, entry)
    assert found["state"] == "setup_retry"
    assert "answers" not in found


def test_strange_values():
    assert shape({"type": "Marie", "integration-id": "marie dupont", "x": None}) == {
        "type": "text",
        "integration-id": "text",
        "x": "null",
    }
    assert shape({"objectId": "s24939"}) == {"objectId": "id: s#"}
    assert shape({"objectId": "tr-flac:28"}) == {"objectId": "id: tr-flac:#"}


def folder(identifier):
    return {
        "type": "ITEM_AUDIO",
        "title": "Marie",
        "resource": {"type": "CONTAINER", "id": {"objectId": identifier}},
    }


async def open_unknown(hass, hass_client, hass_client_no_auth, sonos, ready, pages):
    """Un service inconnu dont l'accueil ne contient que des dossiers."""
    asked = private_site(sonos)
    site = sonos.get

    async def get(path):
        for name, page in pages.items():
            if "/services/76807/" in path and f"/containers/{name}" in path:
                asked.append(path)
                return page
        return await site(path)

    sonos.get = get
    found = await download(hass_client, hass_client_no_auth, ready)
    assert [p for p in PRIVATE if p in json.dumps(found, ensure_ascii=False)] == []
    known, unknown = found["answers"]["systems"][0]["services"]
    assert "folders" not in known["answers"]
    return unknown["answers"]["folders"], asked


async def test_folders_opened_down_to_a_station(hass, hass_client, hass_client_no_auth, sonos, ready):
    """Comme Calm Radio : des genres, puis des stations."""
    station = {"type": "STREAM", "name": "Marie", "id": {"objectId": "channel:12"}}
    folders, asked = await open_unknown(
        hass, hass_client, hass_client_no_auth, sonos, ready,
        {
            "root/browse": {"sections": {"items": [{"items": [folder("genre%3A1"), folder("genre%3A2")]}]}},
            "genre%3A1/resources": {"items": [folder("genre:3")]},
            "genre%3A3/resources": {"items": []},
            "genre%3A3/browse": {"sections": {"items": [{"items": [station]}]}},
        },
    )  # fmt: skip
    assert [(f["id"], f["level"]) for f in folders] == [("id: genre:#", 1), ("id: genre:#", 2)]
    assert "browse" not in folders[0]
    shown = folders[1]["browse"]["structure"]["sections"]["items"]["items"][0]["items"]["items"]
    assert shown == [{"type": "STREAM", "name": "text", "id": {"objectId": "id: channel:#"}}]
    assert not [path for path in asked if "genre%3A2" in path]


async def test_folders_without_end(hass, hass_client, hass_client_no_auth, sonos, ready):
    """Rien a lancer nulle part : s'arreter."""
    many = {"items": [folder(f"genre:{n}") for n in range(30)]}
    folders, _ = await open_unknown(
        hass, hass_client, hass_client_no_auth, sonos, ready, {"root/browse": many, "genre": many}
    )
    assert len(folders) == 6
    assert max(f["level"] for f in folders) == 3


async def test_identifiers_with_an_at_sign(hass, hass_client, hass_client_no_auth, sonos, ready):
    """YouSee a des identifiants avec un "@" : leur format reste lisible, sans rien reveler."""
    playlist = {"type": "PLAYLIST", "name": "a@b.fr", "id": {"objectId": "playlist@marie42"}}
    folders, _ = await open_unknown(
        hass, hass_client, hass_client_no_auth, sonos, ready,
        {
            "root/browse": {"sections": {"items": [{"items": [folder("genre:1")]}]}},
            "genre%3A1/resources": {"items": [playlist]},
        },
    )  # fmt: skip
    shown = folders[0]["resources"]["structure"]["items"]["items"]
    assert shown == [{"type": "PLAYLIST", "name": "text", "id": {"objectId": "id: playlist@x"}}]


async def test_service_like_plex(hass, hass_client, hass_client_no_auth, sonos, ready):
    """Un programme sur l'accueil n'arrete pas la visite, et la recherche generale est essayee."""
    program = {"type": "PROGRAM", "name": "Marie", "id": {"objectId": "library:3:radio:x"}}
    album = {"type": "ALBUM", "name": "Marie", "id": {"objectId": "album:12"}}
    track = {"type": "TRACK", "name": "Marie", "id": {"objectId": "track:34"}}
    pages = {
        "/containers/root/browse": {"sections": {"items": [{"items": [program, folder("library:3")]}]}},
        "/containers/library%3A3/resources": {"items": [album]},
        "/albums/album%3A12/browse": {"tracks": {"items": [track]}},
        "/search?query=love&services=76807": {"services": [{"serviceId": "76807", "resources": [track]}]},
    }
    private_site(sonos)
    site = sonos.get

    async def get(path):
        if "/services/76807/" in path or "services=76807" in path:
            for name, page in pages.items():
                if name in path:
                    return page
        return await site(path)

    sonos.get = get
    found = await download(hass_client, hass_client_no_auth, ready)
    assert "Marie" not in json.dumps(found)
    answers = found["answers"]["systems"][0]["services"][1]["answers"]
    assert [f["id"] for f in answers["folders"]] == ["id: library:#"]
    assert "track:#" in json.dumps(answers["search_all"])
    assert list(answers["lists"]) == ["album"]
    assert "track:#" in json.dumps(answers["lists"])


def test_error_codes():
    for code in ("ERROR_NOT_SUPPORTED", "Client.ServiceUnknownError", "404", 500):
        assert shape({"errorCode": code}) == {"errorCode": code}
    assert shape({"errorCode": "refused for Marie", "reason": "Marie"}) == {
        "errorCode": "text",
        "reason": "text",
    }
    assert shape({"errorCode": 987654321}) == {"errorCode": "int"}


def test_version_matches_the_manifest() -> None:
    """Le fichier de diagnostic annonce la version installee."""
    manifest = Path(const.__file__).with_name("manifest.json")
    installed = json.loads(manifest.read_text(encoding="utf-8"))["version"]
    assert installed.partition("b")[0] == const.VERSION
