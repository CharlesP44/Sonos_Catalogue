"""Lancer une musique a un volume donne, au besoin en montant doucement."""

from __future__ import annotations

import asyncio
from collections.abc import Awaitable, Callable
from time import monotonic

from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError

from .const import DOMAIN, LOGGER

START = 0.02
MIN_STEP = 2.0  # secondes entre deux reglages : inutile de noyer les enceintes
GRACE = 15.0  # le temps que la lecture demarre vraiment
TASKS = f"{DOMAIN}_montees"
STOPPED = {"paused", "idle", "off", "unavailable"}


def _volume(hass: HomeAssistant, entity_id: str) -> float | None:
    state = hass.states.get(entity_id)
    return state.attributes.get("volume_level") if state else None


async def _set(hass: HomeAssistant, entity_id: str, volume: float) -> None:
    await hass.services.async_call(
        "media_player",
        "volume_set",
        {"entity_id": entity_id, "volume_level": round(volume, 2)},
        blocking=True,
    )


async def async_play_at(
    hass: HomeAssistant,
    entity_ids: list[str],
    volume: int | None,
    rise: int,
    play: Callable[[], Awaitable[int]],
) -> None:
    """Regler le volume, lancer la musique, puis monter en arriere-plan."""
    entity_ids = list(dict.fromkeys(entity_ids))
    tasks: dict[str, asyncio.Task] = hass.data.setdefault(TASKS, {})
    for entity_id in entity_ids:  # un nouveau lancement remplace la montee en cours
        if old := tasks.pop(entity_id, None):
            old.cancel()
    if volume is None:
        await play()
        return
    target = volume / 100
    first = min(START, target) if rise else target
    before = {entity_id: _volume(hass, entity_id) for entity_id in entity_ids}
    try:
        for entity_id in entity_ids:
            await _set(hass, entity_id, first)
        await play()
    except Exception:
        for entity_id, value in before.items():
            if value is not None:
                try:
                    await _set(hass, entity_id, value)
                except HomeAssistantError:
                    LOGGER.debug("Volume not restored on %s", entity_id)
        raise
    if first < target:
        for entity_id in entity_ids:
            tasks[entity_id] = hass.async_create_background_task(
                _rise(hass, entity_id, first, target, rise), f"{DOMAIN} volume {entity_id}"
            )


async def _rise(hass: HomeAssistant, entity_id: str, first: float, target: float, seconds: int) -> None:
    """Monter pas a pas ; s'arreter si quelqu'un touche au volume ou coupe la musique."""
    percents = max(1, round((target - first) * 100))
    steps = max(1, min(percents, int(seconds / MIN_STEP)))
    began = monotonic()
    last = previous = first
    try:
        for step in range(1, steps + 1):
            await asyncio.sleep(seconds / steps)
            state = hass.states.get(entity_id)
            if state is None or (state.state in STOPPED and monotonic() - began > GRACE):
                return
            seen = state.attributes.get("volume_level")
            # L'etat peut avoir un reglage de retard : les deux derniers sont les notres.
            if seen is not None and min(abs(seen - last), abs(seen - previous)) > 0.011:
                LOGGER.debug("Volume changed by hand on %s, ramp stopped", entity_id)
                return
            previous, last = last, round(first + (target - first) * step / steps, 2)
            await _set(hass, entity_id, last)
    except HomeAssistantError as err:
        LOGGER.warning("Volume ramp stopped on %s: %s", entity_id, err)
    finally:
        tasks = hass.data.get(TASKS, {})
        if tasks.get(entity_id) is asyncio.current_task():
            del tasks[entity_id]
