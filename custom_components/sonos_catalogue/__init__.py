"""Sonos Catalogue : Amazon Music sur Sonos, depuis Home Assistant."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from homeassistant.components.frontend import add_extra_js_url
from homeassistant.components.http import StaticPathConfig
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers.storage import Store
from homeassistant.helpers.typing import ConfigType
from homeassistant.util import dt as dt_util

from .const import CARDS, DOMAIN, STORAGE_KEY, STORAGE_VERSION, TEXTS, VERSION
from .coordinator import SonosCatalogueCoordinator, SonosCatalogueEntry, new_session

PLATFORMS = [Platform.BUTTON, Platform.SENSOR]
CONFIG_SCHEMA = cv.config_entry_only_config_schema(DOMAIN)


def get_store(hass: HomeAssistant) -> Store[dict[str, Any]]:
    """Stockage prive de la session."""
    return Store(hass, STORAGE_VERSION, STORAGE_KEY, private=True)


async def async_setup(hass: HomeAssistant, config: ConfigType) -> bool:
    """Declarer les cartes, ses commandes et l'action."""
    # Importes ici pour eviter un import circulaire.
    from .actions import async_register  # noqa: PLC0415
    from .report import ReportView  # noqa: PLC0415

    folder = Path(__file__).parent / "frontend"
    await hass.http.async_register_static_paths(
        [StaticPathConfig(f"/{DOMAIN}/{name}", str(folder / name), True) for name in (*CARDS, TEXTS)]
    )
    for name in CARDS:
        add_extra_js_url(hass, f"/{DOMAIN}/{name}?v={VERSION}")
    async_register(hass)
    hass.http.register_view(ReportView())
    return True


async def async_setup_entry(hass: HomeAssistant, entry: SonosCatalogueEntry) -> bool:
    """Demarrer l'integration."""
    store = get_store(hass)
    saved = await store.async_load() or {}
    session = new_session(hass, saved.get("session") or _from_older_version(saved))
    coordinator = SonosCatalogueCoordinator(hass, entry, session, store, saved.get("stats", {}))
    await coordinator.async_config_entry_first_refresh()
    entry.runtime_data = coordinator
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


def _from_older_version(saved: dict[str, Any]) -> dict[str, Any] | None:
    """Reprendre la session enregistree par les versions 0.1 a 0.3."""
    cookies = [c for c in saved.get("cookies") or [] if c["domain"] == "play.sonos.com"]
    ends = [c["expires"] for c in cookies if "session-token" in c["name"] and c.get("expires")]
    if not ends:
        return None
    return {
        "cookies": {c["name"]: c["value"] for c in cookies},
        "fin": dt_util.utc_from_timestamp(min(ends)).isoformat(),
    }


async def async_unload_entry(hass: HomeAssistant, entry: SonosCatalogueEntry) -> bool:
    """Arreter l'integration."""
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)


async def async_remove_entry(hass: HomeAssistant, entry: SonosCatalogueEntry) -> None:
    """Effacer la session enregistree."""
    await get_store(hass).async_remove()
