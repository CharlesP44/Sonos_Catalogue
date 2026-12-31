"""Historique et favoris du compte Sonos, titre en cours et fondu enchaine."""

import base64
import json
from types import SimpleNamespace

import pytest
from soco.exceptions import SoCoUPnPException

from custom_components.sonos_catalogue import player
from custom_components.sonos_catalogue.catalogue import AMAZON

from .test_services import add_speaker, ask


def resource(object_id, service="1000", kind="PLAYLIST", name="X"):
    return {
        "id": {"objectId": object_id, "serviceId": service, "accountId": "1"},
        "type": kind,
        "name": name,
        "images": [{"url": "https://example.com/x.jpg"}],
    }


async def test_recent_and_favorites(hass, sonos, ready, hass_ws_client):
    sonos.account = {
        "history": [
            resource("p1"),
            resource("p1"),
            resource("p2", service="77"),
            resource("x", kind="PODCAST"),
        ],
        "favorites": [
            {"id": {}, "resource": resource("a1", kind="ALBUM")},
            {"resource": {"type": "CONTAINER"}},
        ],
    }
    found = (await ask(hass, hass_ws_client, "compte"))["result"]
    assert [(x["id"], x["service"], x["image"]) for x in found["recents"]] == [
        ("p1", AMAZON, "https://example.com/x.jpg")
    ]
    assert [x["type"] for x in found["favoris"]] == ["album"]


async def test_account_lists_are_optional(hass, sonos, ready, hass_ws_client):
    sonos.site_down = True
    assert (await ask(hass, hass_ws_client, "compte"))["result"] == {"recents": [], "favoris": []}


@pytest.mark.parametrize(
    ("uri", "found"),
    [
        ("x-sonos-spotify:spotify%3atrack%3a6si7?sid=9&flags=8232&sn=6", ("spotify:track:6si7", 9)),
        ("x-sonosprog-http:tr-flac%3a28.flac?sid=2&flags=8232&sn=7", ("tr-flac:28", 2)),
        ("x-sonos-http:song%3a15.mp4?sid=204&flags=8232&sn=5", ("song:15", 204)),
        (
            "x-sonosapi-hls-static:catalog%3atrack%3aasin%3aB0?sid=201&flags=40&sn=2",
            ("catalog:track:asin:B0", 201),
        ),
        ("x-rincon-mp3radio://https://example.com/a.mp3", None),
        ("", None),
    ],
)
def test_parse_uri(uri, found):
    assert player.parse_uri(uri) == found


async def test_playing(hass, sonos, ready, hass_ws_client, monkeypatch):
    speaker = add_speaker(hass, ready)
    fades = [False]

    def crossfade(ip, wanted=None):
        if wanted is not None:
            fades[0] = wanted
        return fades[0]

    monkeypatch.setattr(player, "crossfade", crossfade)
    monkeypatch.setattr(player, "parse_uri", lambda uri: ("t:track:1", 3))
    hass.states.async_set(speaker, "playing", {"media_content_id": "x"})
    extra = {"artistId": "ar1", "containerId": "al1", "containerName": "Album", "containerType": "ALBUM"}
    sonos.playing = {
        "item": {
            "type": "ITEM_TRACK",
            "title": "Titre",
            "resource": {
                "type": "TRACK",
                "id": {"objectId": "t%3Atrack%3A1"},
                "defaults": base64.urlsafe_b64encode(json.dumps(extra).encode()).decode().rstrip("="),
            },
            "customActions": [
                {
                    "action": "ACTION_PLAY_STATION",
                    "resource": {"type": "PROGRAM", "id": {"objectId": "radio-track-1"}},
                }
            ],
        }
    }
    monkeypatch.setattr(player, "service_number", lambda link: 3 if link["key"] == AMAZON else 0)
    found = (await ask(hass, hass_ws_client, "en_cours", enceinte=speaker))["result"]
    assert (found["titre"]["artiste_id"], found["titre"]["album_id"]) == ("ar1", "al1")
    assert (found["radio"]["id"], found["service"], found["fondu"]) == ("radio-track-1", AMAZON, False)
    sonos.playing["item"]["images"] = {"tile1x1": "https://example.com/art.jpg"}
    answer = await ask(hass, hass_ws_client, "pochette", enceinte=speaker)
    assert answer["result"] == {"image": "https://example.com/art.jpg"}
    monkeypatch.setattr(player, "parse_uri", lambda uri: None)
    assert (await ask(hass, hass_ws_client, "pochette", enceinte=speaker))["result"] == {"image": ""}
    answer = await ask(hass, hass_ws_client, "fondu", enceinte=speaker, actif=True)
    assert answer["result"] == {"fondu": True}
    assert fades == [True]


class FakeLeader:
    """Une enceinte qui joue une adresse donnee."""

    def __init__(self, uri="x-rincon-queue:R#0", refusal=None):
        self.group = SimpleNamespace(coordinator=self)
        self.avTransport = SimpleNamespace(GetMediaInfo=lambda args: {"CurrentURI": uri})
        self.refusal = refusal
        self.value = True

    @property
    def cross_fade(self):
        return self.value

    @cross_fade.setter
    def cross_fade(self, wanted):
        if self.refusal:
            raise SoCoUPnPException("refused", self.refusal, "")
        self.value = wanted


@pytest.mark.parametrize(
    ("uri", "found"),
    [
        ("x-rincon-queue:R#0", True),
        ("x-sonosapi-radio:sonos%3a1?sid=303", True),
        ("x-sonos-htastream:R:spdif", None),
        ("x-rincon-stream:R", None),
        ("x-sonos-vli:R:2,airplay:1", None),
    ],
)
def test_crossfade_depends_on_the_source(monkeypatch, uri, found):
    monkeypatch.setattr(player, "connect", lambda ips: [FakeLeader(uri)])
    assert player.crossfade("ip") is found


async def test_crossfade_refused(hass, sonos, ready, hass_ws_client, monkeypatch, caplog):
    speaker = add_speaker(hass, ready)
    leader = FakeLeader(refusal="712")
    monkeypatch.setattr(player, "connect", lambda ips: [leader])
    answer = await ask(hass, hass_ws_client, "fondu", enceinte=speaker, actif=False)
    assert answer["error"]["translation_key"] == "crossfade_unavailable"
    assert "refused by the speaker" not in caplog.text
    leader.refusal = "501"  # une vraie panne reste signalee comme telle
    answer = await ask(hass, hass_ws_client, "fondu", enceinte=speaker, actif=False)
    assert answer["error"]["translation_key"] == "speaker_silent"
    leader.refusal = None
    answer = await ask(hass, hass_ws_client, "fondu", enceinte=speaker, actif=False)
    assert answer["result"] == {"fondu": False}


@pytest.mark.parametrize(
    ("uri", "elsewhere"),
    [("x-rincon-queue:R#0", False), ("x-rincon-queue:R#12", True), ("x-sonos-htastream:R:spdif", False)],
)
def test_queue_of_another_app(monkeypatch, uri, elsewhere):
    """Alexa plays from its own queue: the tracks of ours are not the ones playing."""

    class Queue(list):
        total_matches = 1

    speaker = FakeLeader(uri)
    speaker.get_queue = lambda start, count: Queue([SimpleNamespace(title="As", creator="Sunset")])
    monkeypatch.setattr(player, "connect", lambda ips: [speaker])
    found = player.read_queue("192.0.2.1", 0, 5)
    assert found.get("ailleurs", False) is elsewhere
    assert [t["titre"] for t in found["titres"]] == ([] if elsewhere else ["As"])


@pytest.mark.parametrize(
    ("actions", "possible"),
    [(["Set", "Stop", "Pause", "Play", "SeekTime", "Next"], True), (["Set", "Pause", "SeekTrackNr"], False)],
)
async def test_moving_within_a_track(hass, sonos, ready, hass_ws_client, monkeypatch, actions, possible):
    """Alexa's music cannot be moved: the card must be able to say so."""
    speaker = add_speaker(hass, ready)
    leader = FakeLeader()
    leader.available_actions = actions
    monkeypatch.setattr(player, "connect", lambda ips: [leader])
    answer = await ask(hass, hass_ws_client, "avance", enceinte=speaker)
    assert answer["result"] == {"possible": possible}
