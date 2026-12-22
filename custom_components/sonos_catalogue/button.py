"""Bouton de verification de la connexion."""

from __future__ import annotations

from homeassistant.components.button import ButtonEntity
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .const import DOMAIN
from .coordinator import SonosCatalogueEntry
from .sensor import CatalogueEntity
from .session import SonosError


async def async_setup_entry(
    hass: HomeAssistant,
    entry: SonosCatalogueEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Creer le bouton."""
    async_add_entities([TestLoginButton(entry.runtime_data)])


class TestLoginButton(CatalogueEntity, ButtonEntity):
    """Verifie que l'integration saura se reconnecter seule."""

    _platform = "button"
    _key = "tester_connexion"
    _object_id = "test_connection"
    _attr_icon = "mdi:account-check"
    _attr_entity_category = EntityCategory.DIAGNOSTIC

    @property
    def available(self) -> bool:
        return True

    async def async_press(self) -> None:
        """Refaire une connexion complete."""
        try:
            await self.coordinator.async_test_login()
        except SonosError as err:
            raise HomeAssistantError(
                translation_domain=DOMAIN,
                translation_key="login_failed",
                translation_placeholders={"error": str(err)},
            ) from err
