"""File d'attente et montee du volume."""

import asyncio
from types import SimpleNamespace

from homeassistant.exceptions import HomeAssistantError
import pytest
from pytest_homeassistant.common import async_mock_service

from custom_components.sonos_catalogue import montee, player


class Queue(list):
    total_matches = 0


class Speaker:
    """Une enceinte qui range sa file comme Sonos."""

    def __init__(self):
        self.titles = list("ABCDE")
        self.avTransport = self
        self.group = SimpleNamespace(coordinator=self)

    def get_queue(self, start, count):
        found = Queue(SimpleNamespace(title=t) for t in self.titles[start : start + count])
        found.total_matches = len(self.titles)
        return found

    def ReorderTracksInQueue(self, args):  # noqa: N802 - nom impose par Sonos
        values = dict(args)
        source, before = values["StartingIndex"] - 1, values["InsertBefore"] - 1
        self.titles.insert(before, self.titles[source])
        del self.titles[source + (before <= source)]


@pytest.mark.parametrize(
    ("source", "target", "order"),
    [(0, 4, "BCDEA"), (4, 0, "EABCD"), (1, 2, "ACBDE"), (3, 1, "ADBCE"), (2, 2, "ABCDE")],
)
def test_move(monkeypatch, source, target, order):
    speaker = Speaker()
    monkeypatch.setattr(player, "connect", lambda ips: [speaker])
    assert player.move_track("ip", source, target, "ABCDE"[source])
    assert "".join(speaker.titles) == order


def test_move_refused_when_queue_changed(monkeypatch):
    speaker = Speaker()
    monkeypatch.setattr(player, "connect", lambda ips: [speaker])
    assert not player.move_track("ip", 0, 1, "Autre")
    assert "".join(speaker.titles) == "ABCDE"


@pytest.fixture
def volume(hass, monkeypatch):
    """Une enceinte a 30 %, dont le volume suit les ordres."""
    monkeypatch.setattr(montee, "MIN_STEP", 0.01)
    hass.states.async_set("media_player.a", "playing", {"volume_level": 0.3})
    calls = async_mock_service(hass, "media_player", "volume_set")

    def follow(event):
        level = event.data["service_data"]["volume_level"]
        hass.states.async_set("media_player.a", "playing", {"volume_level": level})

    hass.bus.async_listen("call_service", follow)
    return calls


async def test_rise(hass, volume):
    async def play():
        return 1

    await montee.async_play_at(hass, ["media_player.a"], 20, 1, play)
    task = hass.data[montee.TASKS]["media_player.a"]
    await asyncio.wait_for(task, 5)
    levels = [c.data["volume_level"] for c in volume]
    assert levels[0] == montee.START
    assert levels[-1] == 0.2
    assert levels == sorted(levels)


async def test_volume_restored_on_failure(hass, volume):
    async def play():
        raise HomeAssistantError("refus")

    with pytest.raises(HomeAssistantError):
        await montee.async_play_at(hass, ["media_player.a"], 20, 1, play)
    assert volume[-1].data["volume_level"] == 0.3
