"""Services de musique lies, retires ou en panne."""

from homeassistant.components.frontend import DATA_EXTRA_MODULE_URL
from homeassistant.config_entries import ConfigEntryState
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers import device_registry as dr, entity_registry as er
from homeassistant.setup import async_setup_component
import pytest
from yarl import URL

from custom_components.sonos_catalogue import _fingerprint
from custom_components.sonos_catalogue.catalogue import AMAZON, APPLE, RADIO
from custom_components.sonos_catalogue.actions import _speakers
from custom_components.sonos_catalogue.const import CARDS, DOMAIN, TEXTS


async def ask(hass, hass_ws_client, command, **fields):
    client = await hass_ws_client(hass)
    await client.send_json_auto_id({"type": f"{DOMAIN}/{command}", **fields})
    return await client.receive_json()


def add_speaker(hass, entry):
    device = dr.async_get(hass).async_get_or_create(
        config_entry_id=entry.entry_id,
        identifiers={("sonos", "RINCON_TEST")},
        name="Cuisine",
        configuration_url="http://192.0.2.1:1400/support/review",
    )
    return (
        er.async_get(hass)
        .async_get_or_create(
            "media_player", "sonos", "RINCON_TEST", suggested_object_id="cuisine", device_id=device.id
        )
        .entity_id
    )


async def test_only_linked_services(hass, ready, hass_ws_client):
    answer = await ask(hass, hass_ws_client, "accueil")
    assert [s["id"] for s in answer["result"]["services"]] == [AMAZON, RADIO]
    assert answer["result"]["services"][0]["rangees"][0]["items"][0]["titre"] == "Matin"


async def test_service_linked_later(hass, sonos, ready):
    sonos.services.append(APPLE)
    await ready.runtime_data.async_refresh()
    assert list(ready.runtime_data.services) == [AMAZON, APPLE, RADIO]


async def test_amazon_down_at_startup(hass, sonos, entry, hass_ws_client):
    """Sonos Radio doit marcher meme si Amazon Music ne repond pas."""
    sonos.amazon_down = True
    assert await async_setup_component(hass, DOMAIN, {})
    await hass.async_block_till_done()
    assert entry.state is ConfigEntryState.LOADED
    answer = await ask(hass, hass_ws_client, "accueil")
    assert [s["id"] for s in answer["result"]["services"]] == [AMAZON, RADIO]
    state = hass.states.get("sensor.sonos_catalogue_connection")
    assert state.state == "connecte"
    assert "Amazon Music" in state.attributes["derniere_erreur"]


async def test_amazon_down_keeps_playlists(hass, sonos, ready):
    sonos.amazon_down = True
    await ready.runtime_data.async_refresh()
    assert ready.runtime_data.last_update_success
    assert [p["nom"] for p in ready.runtime_data.data] == ["Matin"]


async def test_no_service_retries(hass, sonos, entry):
    sonos.services = []
    assert await async_setup_component(hass, DOMAIN, {})
    await hass.async_block_till_done()
    assert entry.state is ConfigEntryState.SETUP_RETRY


async def test_removed_service_is_explained(hass, ready):
    speaker = add_speaker(hass, ready)
    with pytest.raises(HomeAssistantError, match="not available"):
        await hass.services.async_call(
            DOMAIN,
            "lire",
            {"entity_id": speaker, "type": "playlist", "identifiant": "x", "source": APPLE},
            blocking=True,
        )


async def test_queue_art(hass, aioclient_mock, ready, hass_ws_client, hass_client_no_auth, monkeypatch):
    """Les pochettes locales passent par une adresse signee."""
    speaker = add_speaker(hass, ready)
    art = "/getaa?s=1&u=x-sonos-http%3asong%253a16.mp4%3fsid%3d204%26flags%3d8232%26sn%3d5"
    tracks = [
        {"titre": "A", "artiste": "", "album": "", "image": art},
        {"titre": "B", "artiste": "", "album": "", "image": "http://ailleurs/x.jpg"},
    ]
    monkeypatch.setattr(
        "custom_components.sonos_catalogue.player.read_queue",
        lambda ip, start, count: {"total": 2, "titres": tracks},
    )
    answer = await ask(hass, hass_ws_client, "file", enceinte=speaker)
    first, second = answer["result"]["titres"]
    assert "authSig=" in first["image"]
    assert second["image"] == ""
    client = await hass_client_no_auth()
    ip = next(iter(_speakers(hass).values()))["ip"]
    aioclient_mock.get(
        URL(f"http://{ip}:1400{art}", encoded=True), content=b"img", headers={"Content-Type": "image/png"}
    )
    shown = await client.get(first["image"])
    assert shown.status == 200
    assert await shown.read() == b"img"
    assert (await client.get(f"/api/{DOMAIN}/pochette/{speaker}?u=/getaa?s=1")).status == 401


async def test_card_addresses(hass, ready, hass_client_no_auth):
    """Les cartes et leurs textes sont servis depuis le meme dossier."""
    addresses = [u for u in hass.data[DATA_EXTRA_MODULE_URL].urls if u.startswith(f"/{DOMAIN}/")]
    assert sorted(a.rsplit("/", 1)[1] for a in addresses) == sorted(CARDS)
    client = await hass_client_no_auth()
    folder = addresses[0].rsplit("/", 1)[0]
    for name in (*CARDS, TEXTS):
        assert (await client.get(f"{folder}/{name}")).status == 200


def test_fingerprint_follows_the_content(tmp_path):
    """Une carte modifiee change d'adresse, meme sans changer de version."""
    file = tmp_path / "card.js"
    file.write_text("a")
    before = _fingerprint([file])
    assert before == _fingerprint([file])
    file.write_text("b")
    assert before != _fingerprint([file])
