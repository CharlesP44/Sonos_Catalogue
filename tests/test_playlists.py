"""Lancer une playlist par son nom, quel que soit le service."""

import json
from pathlib import Path

from homeassistant.exceptions import HomeAssistantError, ServiceValidationError
from homeassistant.util.yaml import load_yaml
import pytest

from custom_components.sonos_catalogue import catalogue
from custom_components.sonos_catalogue.catalogue import AMAZON, APPLE, DEEZER, RADIO, SPOTIFY
from custom_components.sonos_catalogue.const import DOMAIN
from custom_components.sonos_catalogue.session import SonosError

from .test_services import add_speaker

NUMBERS = {AMAZON: "1000", RADIO: "1001", APPLE: "1002", SPOTIFY: "1003", DEEZER: "1004"}


@pytest.fixture
async def launched(hass, sonos, ready, monkeypatch):
    """Tous les services lies ; note ce qui serait lance."""
    sonos.services = list(NUMBERS)
    sonos.library = {}
    sonos.public = {}
    sonos.down = set()
    sonos.asked = []
    before = sonos.get

    async def get(path):
        number = path.split("/services/")[1].split("/")[0] if "/services/" in path else ""
        key = next((k for k, n in NUMBERS.items() if n == number), None)
        if key is None or key == AMAZON and "/search" not in path:
            return await before(path)
        sonos.asked.append(key)
        if key in sonos.down:
            raise SonosError("content: HTTP 503")
        names = (sonos.public if "/search" in path else sonos.library).get(key, [])
        items = [
            {
                "type": "PLAYLIST",
                "name": name,
                "id": {"objectId": f"id-{name}"},
                "resource": {"type": "PLAYLIST", "id": {"objectId": f"id-{name}"}},
            }
            for name in names
        ]
        return (
            {"PLAYLISTS": {"resources": items}}
            if "/search" in path
            else {"total": len(items), "items": items}
        )

    monkeypatch.setattr(sonos, "get", get)
    await ready.runtime_data.async_refresh()
    found = []

    async def play(hass, entity_ids, element, mode, shuffle=False, start_id=None, service=AMAZON):
        found.append((service, element["id"], mode))
        return 1

    monkeypatch.setattr("custom_components.sonos_catalogue.actions.async_play", play)
    speaker = add_speaker(hass, ready)

    async def launch(name, **fields):
        found.clear()
        await hass.services.async_call(
            DOMAIN, "play_playlist", {"entity_id": speaker, "playlist": name, **fields}, blocking=True
        )
        return found[0]

    return launch


async def test_amazon_does_not_wait(sonos, launched):
    sonos.asked.clear()
    assert await launched("matin") == (AMAZON, "p1", "lire")
    assert sonos.asked == []


@pytest.mark.parametrize("key", [APPLE, SPOTIFY, DEEZER])
async def test_own_playlist(sonos, launched, key):
    sonos.library = {key: ["Soirée"]}
    sonos.public = {AMAZON: ["Soirée"]}  # la sienne passe avant
    assert await launched("soirée", mode="add") == (key, "id-Soirée", "ajouter")


async def test_chosen_service(sonos, launched):
    sonos.library = {SPOTIFY: ["Matin"], DEEZER: ["Matin"]}
    assert (await launched("Matin", service="deezer"))[0] == DEEZER
    assert (await launched("Matin", service="spotify"))[0] == SPOTIFY


async def test_public_playlist_needs_the_exact_name(sonos, launched):
    sonos.public = {SPOTIFY: ["Jazz Classics", "Jazz"]}
    assert (await launched("jazz"))[:2] == (SPOTIFY, "id-Jazz")
    with pytest.raises(ServiceValidationError) as caught:
        await launched("Jazz Class")
    assert caught.value.translation_key == "playlist_not_found"


async def test_one_service_down(sonos, launched):
    """Les autres services repondent ; sinon, on dit que c'est une panne."""
    sonos.down = {APPLE}
    sonos.library = {DEEZER: ["Soirée"]}
    assert (await launched("Soirée"))[0] == DEEZER
    with pytest.raises(HomeAssistantError) as caught:
        await launched("Absente")
    assert caught.value.translation_key == "catalogue_unavailable"


async def test_service_not_linked(sonos, ready, launched):
    sonos.services = [AMAZON, RADIO]
    await ready.runtime_data.async_refresh()
    with pytest.raises(ServiceValidationError) as caught:
        await launched("Matin", service="spotify")
    assert caught.value.translation_key == "service_not_enabled"


def test_no_service_is_forgotten():
    """Un service ajoute a SUPPORTED doit aussi pouvoir etre choisi dans l'action."""
    chosen = {key for keys in catalogue.PLAYLIST_SERVICES.values() for key in keys}
    assert chosen == set(catalogue.SUPPORTED) - set(catalogue.STATIONS_ONLY)
    folder = Path(catalogue.__file__).parent
    names = list(catalogue.PLAYLIST_SERVICES)
    fields = load_yaml(str(folder / "services.yaml"))["play_playlist"]["fields"]
    assert fields["service"]["selector"]["select"]["options"] == names
    for file in (folder / "translations").iterdir():
        texts = json.loads(file.read_text(encoding="utf-8"))
        assert list(texts["selector"]["music_service"]["options"]) == names, file.name
