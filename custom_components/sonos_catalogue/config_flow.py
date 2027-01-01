"""Saisie unique du compte Sonos."""

from __future__ import annotations

from collections.abc import Mapping
from datetime import timedelta
from typing import Any

import voluptuous as vol

from homeassistant.components.http.auth import async_sign_path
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
    BooleanSelector,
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
from .catalogue import SUPPORTED, NoService, linked_catalogues, service_key
from .const import CONF_KEEP, CONF_OFFERED, CONF_SERVICES, DOMAIN, LOGGER
from .coordinator import new_session
from .report import FILE, URL
from .session import SonosAuthError, SonosError

EMAIL = TextSelector(TextSelectorConfig(type=TextSelectorType.EMAIL, autocomplete="username"))
PASSWORD = TextSelector(TextSelectorConfig(type=TextSelectorType.PASSWORD, autocomplete="current-password"))


def _password_fields(keep: bool) -> dict[Any, Any]:
    return {vol.Required(CONF_PASSWORD): PASSWORD, vol.Required(CONF_KEEP, default=keep): BooleanSelector()}


def _account(email: str, user_input: dict[str, Any]) -> dict[str, str]:
    """Ce qui est enregistre : le mot de passe seulement si on l'a demande."""
    kept = {CONF_PASSWORD: user_input[CONF_PASSWORD]} if user_input[CONF_KEEP] else {}
    return {CONF_EMAIL: email, **kept}


class SonosCatalogueConfigFlow(ConfigFlow, domain=DOMAIN):
    """Ecran de configuration."""

    VERSION = 1

    @staticmethod
    @callback
    def async_get_options_flow(config_entry: ConfigEntry) -> OptionsFlowWithReload:
        """Choix des services et diagnostic."""
        return SonosCatalogueOptionsFlow()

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
                return self.async_create_entry(
                    title="Sonos Catalogue", data=_account(user_input[CONF_EMAIL], user_input)
                )
            errors["base"] = error
        keep = user_input[CONF_KEEP] if user_input else True
        schema = vol.Schema({vol.Required(CONF_EMAIL): EMAIL, **_password_fields(keep)})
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
        return await self._ask_password("reauth_confirm", self._get_reauth_entry(), user_input)

    async def async_step_reconfigure(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        """Changer le mot de passe, ou choisir de ne plus le garder."""
        return await self._ask_password("reconfigure", self._get_reconfigure_entry(), user_input)

    async def _ask_password(
        self, step: str, entry: ConfigEntry, user_input: dict[str, Any] | None
    ) -> ConfigFlowResult:
        errors: dict[str, str] = {}
        if user_input is not None:
            error = await self._try_login(entry.data[CONF_EMAIL], user_input[CONF_PASSWORD])
            if not error:
                return self.async_update_reload_and_abort(
                    entry, data=_account(entry.data[CONF_EMAIL], user_input)
                )
            errors["base"] = error
        return self.async_show_form(
            step_id=step,
            data_schema=vol.Schema(
                _password_fields(user_input[CONF_KEEP] if user_input else CONF_PASSWORD in entry.data)
            ),
            description_placeholders={"email": entry.data[CONF_EMAIL]},
            errors=errors,
        )


class SonosCatalogueOptionsFlow(OptionsFlowWithReload):
    """Bouton Configurer."""

    async def async_step_init(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        """Choisir quoi faire."""
        return self.async_show_menu(step_id="init", menu_options=["services", "diagnostics"])

    async def async_step_diagnostics(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        """Donner le lien du fichier, valable une heure."""
        if user_input is not None:
            return self.async_create_entry(data=dict(self.config_entry.options))
        address = async_sign_path(self.hass, URL, timedelta(hours=1))
        # Sans target, Home Assistant prendrait le lien pour une de ses pages.
        link = f'<a href="{address}" target="_blank">{FILE}</a>'
        return self.async_show_form(
            step_id="diagnostics", data_schema=vol.Schema({}), description_placeholders={"link": link}
        )

    async def async_step_services(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        """Liste des services lies et pris en charge."""
        if self.config_entry.state is not ConfigEntryState.LOADED:
            return self.async_abort(reason="not_loaded")
        # Un service se choisit avec tous ses comptes.
        linked = list(dict.fromkeys(map(service_key, self.config_entry.runtime_data.linked)))
        errors: dict[str, str] = {}
        if user_input is not None:
            if user_input[CONF_SERVICES]:
                return self.async_create_entry(data={**user_input, CONF_OFFERED: linked})
            errors["base"] = "choose_one"
        current = list(dict.fromkeys(map(service_key, self.config_entry.runtime_data.services)))
        choices = [SelectOptionDict(value=key, label=SUPPORTED[key]) for key in linked]
        return self.async_show_form(
            step_id="services",
            data_schema=vol.Schema(
                {
                    vol.Required(CONF_SERVICES, default=current): SelectSelector(
                        SelectSelectorConfig(options=choices, multiple=True, mode=SelectSelectorMode.LIST)
                    )
                }
            ),
            errors=errors,
        )
