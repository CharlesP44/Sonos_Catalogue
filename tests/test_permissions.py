"""Un utilisateur limite a certaines enceintes ne commande que celles-la."""

from homeassistant.core import Context
from homeassistant.exceptions import Unauthorized, UnknownUser
from homeassistant.helpers import device_registry as dr, entity_registry as er
import pytest

from custom_components.sonos_catalogue import actions, player
from custom_components.sonos_catalogue.const import DOMAIN

from .test_services import add_speaker, ask

ELEMENT = {"type": "playlist", "id": "library:playlist:1"}
ON_ONE_SPEAKER = {
    "en_cours": {},
    "avance": {},
    "fondu": {"actif": True},
    "file": {},
    "deplacer": {"de": 0, "vers": 1, "titre": "x"},
    "enregistrer_file": {"nom": "x"},
}


@pytest.fixture
def rooms(hass, ready, hass_admin_user):
    """La cuisine est permise, le salon non."""
    kitchen = add_speaker(hass, ready)
    device = dr.async_get(hass).async_get_or_create(
        config_entry_id=ready.entry_id,
        identifiers={("sonos", "RINCON_SALON")},
        name="Salon",
        configuration_url="http://192.0.2.2:1400/support/review",
    )
    lounge = er.async_get(hass).async_get_or_create(
        "media_player", "sonos", "RINCON_SALON", suggested_object_id="salon", device_id=device.id
    )
    hass_admin_user.groups = []
    hass_admin_user.mock_policy({"entities": {"entity_ids": {kitchen: True}}})
    return kitchen, lounge.entity_id


@pytest.fixture
def played(monkeypatch):
    calls = []

    async def play(hass, entity_ids, *args, **kwargs):
        calls.append(entity_ids)
        return 1

    monkeypatch.setattr(actions, "async_play", play)
    return calls


async def test_only_allowed_speakers_are_listed(hass, hass_ws_client, hass_admin_user, rooms):
    found = (await ask(hass, hass_ws_client, "accueil"))["result"]
    assert [e["entity_id"] for e in found["enceintes"]] == [rooms[0]]
    assert found["restreint"] is True
    hass_admin_user.mock_policy({"entities": True})
    found = (await ask(hass, hass_ws_client, "accueil"))["result"]
    assert {e["entity_id"] for e in found["enceintes"]} == set(rooms)
    assert found["restreint"] is False


@pytest.mark.parametrize("command", ON_ONE_SPEAKER)
async def test_card_commands_refused(hass, hass_ws_client, monkeypatch, rooms, command):
    def reached(*args):
        raise AssertionError("the speaker was reached")

    monkeypatch.setattr(player, "connect", reached)
    answer = await ask(hass, hass_ws_client, command, enceinte=rooms[1], **ON_ONE_SPEAKER[command])
    assert answer["error"]["translation_key"] == "not_allowed"


async def test_card_play(hass, hass_ws_client, rooms, played):
    """Une seule enceinte interdite dans la liste suffit a refuser."""
    answer = await ask(hass, hass_ws_client, "lire", enceintes=list(rooms), element=ELEMENT)
    assert answer["error"]["translation_key"] == "not_allowed"
    assert played == []
    assert (await ask(hass, hass_ws_client, "lire", enceintes=[rooms[0]], element=ELEMENT))["success"]
    assert played == [[rooms[0]]]


async def test_sonos_playlists_from_an_allowed_speaker(
    hass, hass_ws_client, hass_admin_user, monkeypatch, rooms
):
    asked = []
    monkeypatch.setattr(player, "sonos_playlists", lambda ip: asked.append(ip) or [])
    await ask(hass, hass_ws_client, "playlists_sonos")
    hass_admin_user.mock_policy({"entities": {"entity_ids": {rooms[1]: True}}})
    await ask(hass, hass_ws_client, "playlists_sonos")
    hass_admin_user.mock_policy({})
    assert (await ask(hass, hass_ws_client, "playlists_sonos"))["result"] == {"playlists": []}
    assert asked == ["192.0.2.1", "192.0.2.2"]


@pytest.mark.parametrize(
    ("action", "data"),
    [
        ("play", {"type": "playlist", "id": "1"}),
        ("lire", {"type": "playlist", "identifiant": "1"}),
        ("play_playlist", {"playlist": "Matin"}),
        ("lire_playlist", {"playlist": "Matin"}),
        ("play_station", {"station": "Jazz"}),
        ("lire_station", {"station": "Jazz"}),
    ],
)
async def test_actions_refused(hass, hass_admin_user, rooms, played, action, data):
    async def call(user_id):
        await hass.services.async_call(
            DOMAIN,
            action,
            {"entity_id": list(rooms), **data},
            blocking=True,
            context=Context(user_id=user_id),
        )

    with pytest.raises(Unauthorized):
        await call(hass_admin_user.id)
    with pytest.raises(UnknownUser):
        await call("inconnu")
    assert played == []


async def test_allowed_action_and_automation(hass, hass_admin_user, rooms, played):
    data = {"type": "playlist", "id": "1"}
    await hass.services.async_call(
        DOMAIN,
        "play",
        {"entity_id": rooms[0], **data},
        blocking=True,
        context=Context(user_id=hass_admin_user.id),
    )
    await hass.services.async_call(DOMAIN, "play", {"entity_id": list(rooms), **data}, blocking=True)
    assert played == [[rooms[0]], list(rooms)]


async def test_queue_art_refused(hass, hass_client, monkeypatch, rooms):
    asked = []

    def session(hass):
        asked.append(1)
        raise TimeoutError

    monkeypatch.setattr(actions, "async_get_clientsession", session)
    client = await hass_client()
    path = actions._packed("/getaa?s=1")
    for room, reached in ((rooms[1], 0), (rooms[0], 1)):
        assert (await client.get(f"{actions.ART_URL}/{room}?u={path}")).status == 404
        assert len(asked) == reached
