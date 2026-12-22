"""Saisie unique du compte Sonos."""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any

import voluptuous as vol

from homeassistant.config_entries import (
    ConfigEntry,
    ConfigEntryState,
    ConfigFlow,
    ConfigFlowResult,
    OptionsFlowWithReload,
)
from homeassistant.const import CONF_EMAIL, CONF_PASSWORD
from homeassistant.core import callback
from homeassistant.helpers.selector import (
    SelectOptionDict,
    SelectSelector,
    SelectSelectorConfig,
    SelectSelectorMode,
    TextSelector,
    TextSelectorConfig,
    TextSelectorType,
)
from homeassistant.util import dt as dt_util

from . import get_store
from .catalogue import SUPPORTED, NoService, linked_catalogues
from .const import CONF_OFFERED, CONF_SERVICES, DOMAIN, LOGGER
from .coordinator import new_session
from .session import SonosAuthError, SonosError

EMAIL = TextSelector(TextSelectorConfig(type=TextSelectorType.EMAIL, autocomplete="username"))
PASSWORD = TextSelector(TextSelectorConfig(type=TextSelectorType.PASSWORD, autocomplete="current-password"))


class SonosCatalogueConfigFlow(ConfigFlow, domain=DOMAIN):
    """Ecran de configuration."""

    VERSION = 1

    @staticmethod
    @callback
    def async_get_options_flow(config_entry: ConfigEntry) -> OptionsFlowWithReload:
        """Choix des services."""
        return ServicesOptionsFlow()

    async def _try_login(self, email: str, password: str) -> str | None:
        session = new_session(self.hass)
        try:
            await session.open(email, password)
            await linked_catalogues(session)
        except SonosAuthError as err:
            LOGGER.warning("Sonos sign-in refused: %s", err)
            return "invalid_auth"
        except NoService:
            return "no_service"
        except SonosError as err:
            LOGGER.warning("Sonos sign-in failed: %s", err)
            return "cannot_connect"
        store = get_store(self.hass)
        stats = (await store.async_load() or {}).get("stats", {})
        now = dt_util.utcnow().isoformat()
        stats = {"premiere_connexion": now, **stats, "derniere_connexion": now, "derniere_erreur": None}
        await store.async_save({"session": session.export(), "stats": stats})
        return None

    async def async_step_user(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        """Premiere configuration."""
        errors: dict[str, str] = {}
        if user_input is not None:
            error = await self._try_login(user_input[CONF_EMAIL], user_input[CONF_PASSWORD])
            if not error:
                return self.async_create_entry(title="Sonos Catalogue", data=user_input)
            errors["base"] = error
        schema = vol.Schema({vol.Required(CONF_EMAIL): EMAIL, vol.Required(CONF_PASSWORD): PASSWORD})
        suggested = {CONF_EMAIL: user_input[CONF_EMAIL]} if user_input else {}
        return self.async_show_form(
            step_id="user",
            data_schema=self.add_suggested_values_to_schema(schema, suggested),
            errors=errors,
        )

    async def async_step_reauth(self, entry_data: Mapping[str, Any]) -> ConfigFlowResult:
        """Mot de passe change ou refuse."""
        return await self.async_step_reauth_confirm()

    async def async_step_reauth_confirm(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        """Redemander seulement le mot de passe."""
        entry = self._get_reauth_entry()
        errors: dict[str, str] = {}
        if user_input is not None:
            error = await self._try_login(entry.data[CONF_EMAIL], user_input[CONF_PASSWORD])
            if not error:
                return self.async_update_reload_and_abort(
                    entry, data_updates={CONF_PASSWORD: user_input[CONF_PASSWORD]}
                )
            errors["base"] = error
        return self.async_show_form(
            step_id="reauth_confirm",
            data_schema=vol.Schema({vol.Required(CONF_PASSWORD): PASSWORD}),
            description_placeholders={"email": entry.data[CONF_EMAIL]},
            errors=errors,
        )


class ServicesOptionsFlow(OptionsFlowWithReload):
    """Cocher les services a afficher dans la carte."""

    async def async_step_init(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        """Liste des services lies et pris en charge."""
        if self.config_entry.state is not ConfigEntryState.LOADED:
            return self.async_abort(reason="not_loaded")
        linked = self.config_entry.runtime_data.linked
        errors: dict[str, str] = {}
        if user_input is not None:
            if user_input[CONF_SERVICES]:
                return self.async_create_entry(data={**user_input, CONF_OFFERED: list(linked)})
            errors["base"] = "choose_one"
        current = self.config_entry.runtime_data.services
        choices = [SelectOptionDict(value=key, label=SUPPORTED[key]) for key in linked]
        return self.async_show_form(
            step_id="init",
            data_schema=vol.Schema(
                {
                    vol.Required(CONF_SERVICES, default=list(current)): SelectSelector(
                        SelectSelectorConfig(options=choices, multiple=True, mode=SelectSelectorMode.LIST)
                    )
                }
            ),
            errors=errors,
        )
