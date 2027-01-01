"""Maintien de la session et lecture des playlists."""

from __future__ import annotations

import asyncio
from collections.abc import Awaitable, Callable
from datetime import datetime
from time import monotonic
from typing import Any

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import CONF_EMAIL, CONF_PASSWORD
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ConfigEntryAuthFailed
from homeassistant.helpers.aiohttp_client import async_create_clientsession, async_get_clientsession
from homeassistant.helpers.storage import Store
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed
from homeassistant.util import dt as dt_util

from .catalogue import AMAZON, APPLE, RADIO, Catalogue, linked_catalogues, service_key
from .const import (
    CACHE_SIZE,
    CONF_OFFERED,
    CONF_SERVICES,
    DOMAIN,
    LOGGER,
    MIN_LOGIN_INTERVAL,
    UPDATE_INTERVAL,
)
from .logos import fetch_logos
from .session import (
    SonosAuthError,
    SonosError,
    SonosSession,
    SonosSessionExpired,
    new_cookie_jar,
)

type SonosCatalogueEntry = ConfigEntry[SonosCatalogueCoordinator]


def new_session(hass: HomeAssistant, saved: dict[str, Any] | None = None) -> SonosSession:
    """Session independante, avec ses propres cookies."""
    return SonosSession(async_create_clientsession(hass, cookie_jar=new_cookie_jar()), saved)


class SonosCatalogueCoordinator(DataUpdateCoordinator[list[dict[str, Any]]]):
    """Prolonge la session, et se reconnecte seul si elle est terminee."""

    config_entry: SonosCatalogueEntry

    def __init__(
        self,
        hass: HomeAssistant,
        entry: SonosCatalogueEntry,
        session: SonosSession,
        store: Store[dict[str, Any]],
        stats: dict[str, Any],
    ) -> None:
        super().__init__(hass, LOGGER, config_entry=entry, name=DOMAIN, update_interval=UPDATE_INTERVAL)
        self.session = session
        self.linked: dict[str, Catalogue] = {}
        self.logos: dict[str, str] = {}
        self._session_lock = asyncio.Lock()
        self._cache: dict[tuple[str, ...], tuple[float, Any]] = {}
        self.store = store
        self.stats = {
            "premiere_connexion": None,
            "derniere_connexion": None,
            "dernier_controle": None,
            "controles_reussis": 0,
            "reconnexions": 0,
            "test_connexion": None,
            "derniere_erreur": None,
            **stats,
        }

    async def _async_update_data(self) -> list[dict[str, Any]]:
        try:
            async with self._session_lock:
                if not await self.session.renew():
                    await self._reconnect()
            # Relu a chaque controle : un service lie depuis apparait tout seul.
            self.linked = await linked_catalogues(self.session)
            playlists, logos = await asyncio.gather(
                self._amazon_playlists(), fetch_logos(async_get_clientsession(self.hass))
            )
            self.logos = logos or self.logos
        except SonosAuthError as err:
            self.stats["derniere_erreur"] = str(err)
            raise ConfigEntryAuthFailed(str(err)) from err
        except SonosError as err:
            self.stats["derniere_erreur"] = str(err)
            raise UpdateFailed(str(err)) from err
        else:
            self.stats["dernier_controle"] = dt_util.utcnow().isoformat()
            self.stats["controles_reussis"] += 1
            return playlists
        finally:
            await self.async_save()

    async def _amazon_playlists(self) -> list[dict[str, Any]]:
        """Playlists Amazon Music. Une panne d'Amazon ne doit pas bloquer les autres services."""
        amazon = self.find(AMAZON)
        if amazon is None:
            return []
        try:
            return await amazon.playlists()
        except SonosError as err:
            LOGGER.warning("Amazon Music playlists unavailable: %s", err)
            self.stats["derniere_erreur"] = f"Amazon Music: {err}"
            return self.data or []  # garder la derniere liste connue

    @property
    def services(self) -> dict[str, Catalogue]:
        """Services choisis dans les options ; tous par defaut, comme ceux ajoutes depuis."""
        options = self.config_entry.options
        chosen = options.get(CONF_SERVICES)
        # Avant la 1.2.0, seuls ces trois services etaient proposes.
        offered = options.get(CONF_OFFERED, (AMAZON, APPLE, RADIO))
        active = {
            k: c
            for k, c in self.linked.items()
            if chosen is None or service_key(k) in chosen or service_key(k) not in offered
        }
        return active or self.linked

    def find(self, service: str) -> Catalogue | None:
        """Un compte par son adresse. Le nom du service seul, ou un compte retire, donne le compte habituel."""
        services = self.services
        if service in services:
            return services[service]
        same = [c for c in services.values() if c.key == service_key(service)]
        return next((c for c in same if c.default), None)

    async def async_call[T](self, action: Callable[[], Awaitable[T]]) -> T:
        """Interroger le catalogue, en rouvrant la session si besoin."""
        try:
            return await action()
        except SonosSessionExpired:
            async with self._session_lock:
                if not await self.session.renew():
                    await self._reconnect()
                await self.async_save()
            return await action()

    async def async_cached[T](
        self, key: tuple[str, ...], seconds: float, action: Callable[[], Awaitable[T]]
    ) -> T:
        """Garder une page du catalogue quelques minutes : y revenir est immediat."""
        now = monotonic()
        if (known := self._cache.get(key)) and known[0] > now:
            return known[1]
        value = await self.async_call(action)
        self._cache = {k: v for k, v in list(self._cache.items())[-CACHE_SIZE:] if v[0] > now}
        self._cache[key] = (now + seconds, value)
        return value

    async def _reconnect(self) -> None:
        if CONF_PASSWORD not in self.config_entry.data:
            # Mot de passe non garde : Home Assistant le redemande tout de suite.
            self.config_entry.async_start_reauth(self.hass)
            raise SonosAuthError("session ended, the password is not kept")
        last = dt_util.parse_datetime(self.stats["derniere_connexion"] or "")
        if last and dt_util.utcnow() - last < MIN_LOGIN_INTERVAL:
            raise SonosError("session lost, trying again within the hour")
        self.stats["derniere_connexion"] = dt_util.utcnow().isoformat()
        await self._open_session()
        self.stats["reconnexions"] += 1
        LOGGER.info("Sonos session reopened automatically")

    async def async_test_login(self) -> None:
        """Refaire une vraie connexion, ou prolonger la session sans mot de passe garde.

        En cas d'echec, la session en cours est gardee.
        """
        async with self._session_lock:
            if CONF_PASSWORD in self.config_entry.data:
                self.stats["derniere_connexion"] = dt_util.utcnow().isoformat()
            try:
                if CONF_PASSWORD in self.config_entry.data:
                    await self._open_session()
                elif not await self.session.renew():
                    await self._reconnect()
                self.stats["test_connexion"] = "ok"
            except SonosError as err:
                self.stats["test_connexion"] = f"failed: {err}"
                raise
            finally:
                await self.async_save()
                self.async_update_listeners()

    async def _open_session(self) -> None:
        session = new_session(self.hass)
        await session.open(self.config_entry.data[CONF_EMAIL], self.config_entry.data[CONF_PASSWORD])
        self.session = session
        for catalogue in self.linked.values():
            catalogue.session = session

    async def async_save(self) -> None:
        """Garder la session pour les redemarrages."""
        await self.store.async_save({"session": self.session.export(), "stats": self.stats})

    @property
    def session_end(self) -> datetime | None:
        """Fin de validite de la session en cours."""
        return dt_util.parse_datetime(self.session.ends_at or "")
