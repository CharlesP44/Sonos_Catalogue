"""Capteurs de suivi du test."""

from __future__ import annotations

from datetime import datetime
from typing import Any

from homeassistant.components.sensor import SensorDeviceClass, SensorEntity
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.helpers.device_registry import DeviceEntryType, DeviceInfo
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN, VERSION
from .coordinator import SonosCatalogueCoordinator, SonosCatalogueEntry


async def async_setup_entry(
    hass: HomeAssistant,
    entry: SonosCatalogueEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Creer les capteurs."""
    coordinator = entry.runtime_data
    async_add_entities(
        [ConnectionSensor(coordinator), SessionEndSensor(coordinator), PlaylistsSensor(coordinator)]
    )


class CatalogueEntity(CoordinatorEntity[SonosCatalogueCoordinator]):
    """Base commune des entites."""

    _platform = "sensor"
    _attr_has_entity_name = True
    _key: str  # ne change pas : il identifie l'entite chez les utilisateurs
    _object_id: str

    def __init__(self, coordinator: SonosCatalogueCoordinator) -> None:
        super().__init__(coordinator)
        self._attr_translation_key = self._key
        self._attr_unique_id = f"{DOMAIN}_{self._key}"
        self.entity_id = f"{self._platform}.{DOMAIN}_{self._object_id}"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, "compte")},
            name="Sonos Catalogue",
            entry_type=DeviceEntryType.SERVICE,
        )


class ConnectionSensor(CatalogueEntity, SensorEntity):
    """Etat de la connexion, visible meme en cas de panne."""

    _key = "connexion"
    _object_id = "connection"
    _attr_device_class = SensorDeviceClass.ENUM
    _attr_options = ["connecte", "erreur"]
    _attr_icon = "mdi:cloud-check-variant"
    _attr_entity_category = EntityCategory.DIAGNOSTIC

    @property
    def available(self) -> bool:
        return True

    @property
    def native_value(self) -> str:
        return "connecte" if self.coordinator.last_update_success else "erreur"

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        return {**self.coordinator.stats, "version": VERSION}


class SessionEndSensor(CatalogueEntity, SensorEntity):
    """Date de fin de la session en cours."""

    _key = "fin_session"
    _object_id = "session_end"
    _attr_device_class = SensorDeviceClass.TIMESTAMP
    _attr_entity_category = EntityCategory.DIAGNOSTIC

    @property
    def native_value(self) -> datetime | None:
        return self.coordinator.session_end


class PlaylistsSensor(CatalogueEntity, SensorEntity):
    """Nombre de playlists, avec leur liste en attribut."""

    _key = "playlists"
    _object_id = "playlists"
    _attr_icon = "mdi:playlist-music"
    _unrecorded_attributes = frozenset({"playlists"})

    @property
    def native_value(self) -> int:
        return len(self.coordinator.data)

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        return {"playlists": self.coordinator.data}
