"""Commandes de la carte et action pour les automatisations."""

from __future__ import annotations

import asyncio
from base64 import urlsafe_b64decode, urlsafe_b64encode
from collections.abc import Awaitable, Callable
from datetime import timedelta
from functools import partial
import random
from typing import Any
from urllib.parse import urlparse

from aiohttp import ClientError, web
import voluptuous as vol
from yarl import URL

from homeassistant.auth.models import User
from homeassistant.auth.permissions.const import POLICY_CONTROL, POLICY_READ
from homeassistant.components import websocket_api
from homeassistant.components.http import KEY_HASS_USER, HomeAssistantView
from homeassistant.components.http.auth import async_sign_path
from homeassistant.config_entries import ConfigEntryState
from homeassistant.core import HomeAssistant, ServiceCall, callback
from homeassistant.exceptions import HomeAssistantError, ServiceValidationError, Unauthorized, UnknownUser
from homeassistant.helpers import config_validation as cv, device_registry as dr, entity_registry as er

from homeassistant.helpers.aiohttp_client import async_get_clientsession

from . import player
from .const import DOMAIN, LOGGER
from .catalogue import (
    AMAZON,
    PLAYLIST_SERVICES,
    RADIO,
    RECENT,
    STATIONS_ONLY,
    Catalogue,
    account_items,
)
from .coordinator import SonosCatalogueCoordinator
from .montee import async_play_at
from .session import SonosError

MODES = ["lire", "ensuite", "ajouter"]
LAUNCHER = f"{DOMAIN}_launcher"
HOME_KEPT = 1800  # secondes pendant lesquelles une page deja lue est gardee
PAGE_KEPT = 600
NAMES_KEPT = 300
COPIES = 5  # exemplaires compares quand une playlist arrive vide
RECENT_KEPT = 45  # l'historique bouge a chaque lancement
SONOS_PLAYLIST = "playlist_sonos"
ART_URL = f"/api/{DOMAIN}/pochette"
LOCAL_ART = "/getaa?"
# Reglages communs aux actions : volume final et duree de la montee, en secondes.
VOLUME = {
    vol.Optional("volume"): vol.All(vol.Coerce(int), vol.Range(min=1, max=100)),
    vol.Optional("ramp", default=0): vol.All(vol.Coerce(int), vol.Range(min=0, max=3600)),
}

SPEAKERS = vol.All(cv.entity_ids, vol.Length(min=1))
QUEUE_MODES = {"play": "lire", "next": "ensuite", "add": "ajouter"}
TYPES = {"track": "titre", "sonos_playlist": SONOS_PLAYLIST}
OLD_FIELDS = {
    "identifiant": "id",
    "source": "service",
    "titre": "title",
    "aleatoire": "shuffle",
    "montee": "ramp",
}


def _from_french(data: dict[str, Any]) -> dict[str, Any]:
    """Champs des actions d'avant la version 1.1."""
    found = {OLD_FIELDS.get(key, key): value for key, value in data.items()}
    for key, names in (("type", TYPES), ("mode", QUEUE_MODES)):
        old = {french: english for english, french in names.items()}
        if key in found:
            found[key] = old.get(found[key], found[key])
    return found


ELEMENT = vol.Schema(
    {
        vol.Required("type"): vol.In(["playlist", "album", "titre", "station", SONOS_PLAYLIST]),
        vol.Required("id"): vol.All(cv.string, vol.Length(min=1, max=500)),
        vol.Optional("titre", default=""): cv.string,
        vol.Optional("artiste", default=""): cv.string,
        vol.Optional("album", default=""): cv.string,
        vol.Optional("image", default=""): cv.string,
        vol.Optional("duree", default=0): vol.Coerce(int),
    },
    extra=vol.REMOVE_EXTRA,
)


def _coordinator(hass: HomeAssistant) -> SonosCatalogueCoordinator:
    for entry in hass.config_entries.async_entries(DOMAIN):
        if entry.state is ConfigEntryState.LOADED:
            return entry.runtime_data
    raise problem("not_connected")


def _catalogue(coordinator: SonosCatalogueCoordinator, key: str | None = None) -> Catalogue:
    if key is None:
        return next(iter(coordinator.services.values()))
    found = coordinator.find(key)
    if found is None:
        raise problem("service_not_enabled")
    return found


@callback
def _speakers(hass: HomeAssistant) -> dict[str, dict[str, str]]:
    """Enceintes de l'integration Sonos de Home Assistant."""
    devices = dr.async_get(hass)
    found = {}
    for entity in er.async_get(hass).entities.values():
        if entity.platform != "sonos" or entity.domain != "media_player" or entity.disabled:
            continue
        device = devices.async_get(entity.device_id) if entity.device_id else None
        ip = urlparse(device.configuration_url or "").hostname if device else None
        if device and ip:
            found[entity.entity_id] = {"nom": device.name or entity.entity_id, "ip": ip}
    return found


@callback
def _allowed(hass: HomeAssistant, user: User) -> dict[str, dict[str, str]]:
    """Enceintes que cet utilisateur a le droit de commander."""
    return {k: v for k, v in _speakers(hass).items() if user.permissions.check_entity(k, POLICY_CONTROL)}


def _guarded(
    hass: HomeAssistant, action: Callable[[ServiceCall], Awaitable[None]]
) -> Callable[[ServiceCall], Awaitable[None]]:
    """Refuser une action sur une enceinte interdite, comme les actions media_player."""

    async def checked(call: ServiceCall) -> None:
        # Une automatisation n'agit au nom de personne : rien a verifier.
        if call.context.user_id:
            user = await hass.auth.async_get_user(call.context.user_id)
            if user is None:
                raise UnknownUser(context=call.context)
            for entity_id in call.data["entity_id"]:
                if not user.permissions.check_entity(entity_id, POLICY_CONTROL):
                    raise Unauthorized(context=call.context, entity_id=entity_id, permission=POLICY_CONTROL)
        await action(call)

    return checked


class EmptyList(HomeAssistantError):
    """Le service ne donne aucun titre."""


def problem(
    key: str, kind: type[HomeAssistantError] = HomeAssistantError, **values: str
) -> HomeAssistantError:
    """Une erreur que Home Assistant et les cartes traduisent."""
    return kind(translation_domain=DOMAIN, translation_key=key, translation_placeholders=values)


class Launcher:
    """Lancer vite. Le dernier choix fait sur une enceinte remplace les precedents."""

    def __init__(self, hass: HomeAssistant) -> None:
        self.hass = hass
        self._locks: dict[str, asyncio.Lock] = {}
        self._latest: dict[str, int] = {}  # numero du dernier lancement de chaque enceinte
        self._count = 0

    def _claim(self, ips: list[str]) -> Callable[[], bool]:
        """Prendre la main sur ces enceintes. Renvoie de quoi savoir si on l'a perdue."""
        self._count += 1
        number = self._count
        for ip in ips:
            self._latest[ip] = number
        return lambda: any(self._latest[ip] != number for ip in ips)

    async def _take(self, ips: list[str]) -> Callable[[], None]:
        """Reserver ces enceintes, toujours dans le meme ordre. Renvoie de quoi les liberer."""
        held: list[asyncio.Lock] = []

        def free() -> None:
            while held:
                held.pop().release()

        try:
            for ip in sorted(ips):
                lock = self._locks.setdefault(ip, asyncio.Lock())
                await lock.acquire()
                held.append(lock)
        except BaseException:
            free()
            raise
        return free

    async def play(
        self,
        coordinator: SonosCatalogueCoordinator,
        catalogue: Catalogue,
        ips: list[str],
        element: dict[str, Any],
        mode: str,
        shuffle: bool,
        start_id: str | None,
    ) -> int:
        """Nombre de titres lances. 0 : un choix plus recent l'a remplace."""
        link = catalogue.link
        if mode != "lire":
            return await self._add(coordinator, catalogue, ips, element, mode, shuffle)
        stale = self._claim(ips)
        free = await self._take(ips)
        handed_over = False
        try:
            if stale():
                return 0
            if element["type"] == "station":
                leader, count = await self._run(player.play_station, ips, element, link), 1
            elif element["type"] == "titre":
                leader, count = await self._run(player.insert, ips, element, [element], link, mode)
            else:
                leader = await self._run(player.prepare, ips)
                count = await self._run(player.start_container, leader, element, link, shuffle, start_id)
                rest = None
                if not count:
                    try:
                        count, rest = await self._one_by_one(
                            coordinator, catalogue, leader, element, shuffle, start_id, stale
                        )
                    except EmptyList:
                        copy = await _other_copy(coordinator, catalogue, element)
                        if stale():
                            return 0
                        if copy is None:
                            raise
                        count = await self._run(player.start_container, leader, copy, link, shuffle, None)
                        if not count:
                            count, rest = await self._one_by_one(
                                coordinator, catalogue, leader, copy, shuffle, None, stale
                            )
                    if rest:
                        self.hass.async_create_background_task(
                            self._complete(rest, free), f"{DOMAIN} chargement"
                        )
                        handed_over = True
            await self._check(leader, stale)
            return 0 if stale() else count
        finally:
            if not handed_over:
                free()

    async def play_sonos_playlist(self, ips: list[str], playlist_id: str, shuffle: bool) -> int:
        """Lancer une playlist enregistree dans Sonos."""
        stale = self._claim(ips)
        free = await self._take(ips)
        try:
            if stale():
                return 0
            leader, size = await self._run(player.play_sonos_playlist, ips, playlist_id, shuffle)
            if size is None:
                raise problem("playlist_gone")
            if not size:
                raise problem("nothing_to_play")
            await self._check(leader, stale)
            return 0 if stale() else size
        finally:
            free()

    async def _check(self, leader: Any, stale: Callable[[], bool]) -> None:
        if not await self._run(player.wait_playing, leader, stale):
            LOGGER.warning("The speaker accepted the music but did not start playing")
            raise problem("not_started")

    async def _add(
        self,
        coordinator: SonosCatalogueCoordinator,
        catalogue: Catalogue,
        ips: list[str],
        element: dict[str, Any],
        mode: str,
        shuffle: bool,
    ) -> int:
        """Ajouter a la file sans changer ce qui joue."""
        free = await self._take(ips)
        try:
            tracks = [element] if element["type"] == "titre" else []
            count = 0
            if tracks or not shuffle:
                _, count = await self._run(player.insert, ips, element, tracks, catalogue.link, mode)
            if not count:
                tracks = await coordinator.async_call(
                    partial(catalogue.tracks, element["type"], element["id"])
                )
                if not tracks and (copy := await _other_copy(coordinator, catalogue, element)):
                    element = copy
                    tracks = await coordinator.async_call(
                        partial(catalogue.tracks, element["type"], element["id"])
                    )
                if not tracks:
                    raise problem("nothing_to_play")
                if shuffle:
                    random.shuffle(tracks)
                _, count = await self._run(player.insert, ips, element, tracks, catalogue.link, mode)
            return count
        finally:
            free()

    async def _one_by_one(
        self,
        coordinator: SonosCatalogueCoordinator,
        catalogue: Catalogue,
        leader: Any,
        element: dict[str, Any],
        shuffle: bool,
        start_id: str | None,
        stale: Callable[[], bool],
    ) -> tuple[int, Callable[[], Awaitable[None]] | None]:
        """Quand l'enceinte refuse la liste entiere : les titres un par un, la suite en arriere-plan."""
        link = catalogue.link

        async def page(offset: int, count: int) -> tuple[list[dict[str, Any]], int, int]:
            return await coordinator.async_call(
                partial(catalogue.tracks_page, element["type"], element["id"], offset, count)
            )

        tracks, offset, total = await page(0, catalogue.page if shuffle else catalogue.first_page)
        while offset < total and (not tracks or (start_id and all(t["id"] != start_id for t in tracks))):
            more, offset, total = await page(offset, catalogue.page)
            tracks += more
        if not tracks:
            raise problem("nothing_to_play", EmptyList)
        start = next((i for i, t in enumerate(tracks) if t["id"] == start_id), 0)
        waiting: list[dict[str, Any]] = []
        if shuffle:
            random.shuffle(tracks)
            if offset < total:  # le reste sera melange avec la suite
                tracks, waiting = tracks[:3], tracks[3:]
        size = await self._run(player.start_list, leader, tracks, link, start, stale)
        if offset >= total:
            return total, None

        async def rest() -> None:
            nonlocal offset, total, waiting, size
            while offset < total and not stale():
                more, offset, total = await page(offset, catalogue.page)
                waiting += more
                if shuffle and offset < total:
                    continue
                if shuffle:
                    random.shuffle(waiting)
                size = await self._run(player.append, leader, waiting, link, size, stale)
                waiting = []
                if size is None:
                    LOGGER.debug("Queue changed elsewhere, loading stopped")
                    return

        return total, rest

    async def _complete(self, rest: Callable[[], Awaitable[None]], free: Callable[[], None]) -> None:
        """Charger la suite pendant que la musique joue."""
        try:
            await rest()
        except (SonosError, HomeAssistantError) as err:
            LOGGER.warning("Playlist only partly loaded: %s", err)
        finally:
            free()

    async def _run(self, action: Any, *args: Any) -> Any:
        try:
            return await self.hass.async_add_executor_job(action, *args)
        except Exception as err:
            LOGGER.exception("Command refused by the speaker")
            raise problem("speaker_refused", error=type(err).__name__) from err


async def async_play(
    hass: HomeAssistant,
    entity_ids: list[str],
    element: dict[str, Any],
    mode: str,
    shuffle: bool = False,
    start_id: str | None = None,
    service: str = AMAZON,
) -> int:
    """Lancer un element du catalogue. Renvoie le nombre de titres."""
    known = _speakers(hass)
    if unknown := [e for e in entity_ids if e not in known]:
        raise problem("unknown_speaker", ServiceValidationError, speakers=", ".join(unknown))
    ips = [known[e]["ip"] for e in dict.fromkeys(entity_ids)]
    launcher: Launcher = hass.data[LAUNCHER]
    if element["type"] == SONOS_PLAYLIST:
        return await launcher.play_sonos_playlist(ips, element["id"], shuffle)
    coordinator = _coordinator(hass)
    catalogue = _catalogue(coordinator, service)
    try:
        return await launcher.play(coordinator, catalogue, ips, element, mode, shuffle, start_id)
    except SonosError as err:
        raise problem("catalogue_unavailable", error=str(err)) from err


def _named(items: list[dict[str, Any]], wanted: str) -> dict[str, Any] | None:
    """L'element qui porte ce nom : a l'identique d'abord, puis sans tenir compte des majuscules."""
    return next((i for i in items if i["titre"] == wanted), None) or next(
        (i for i in items if i["titre"].casefold() == wanted.casefold()), None
    )


async def _other_copy(
    coordinator: SonosCatalogueCoordinator, catalogue: Catalogue, element: dict[str, Any]
) -> dict[str, Any] | None:
    """Un exemplaire non vide de la meme playlist.

    Amazon garde plusieurs exemplaires d'une playlist partagee, et n'en donne pas toujours
    les titres a Sonos. La recherche en trouve d'autres, au meme nom.
    """
    name = (element.get("titre") or "").strip()
    if element["type"] != "playlist" or not name:
        return None

    async def size(item: dict[str, Any]) -> int:
        try:
            tracks, _, total = await coordinator.async_call(
                partial(catalogue.tracks_page, "playlist", item["id"], 0, catalogue.first_page)
            )
        except SonosError:
            return 0
        return total if tracks else 0

    try:
        rows = await coordinator.async_call(partial(catalogue.search, name))
    except SonosError as err:
        LOGGER.debug("No other copy of an empty playlist: %s", err)
        return None
    copies = [
        item
        for row in rows
        for item in row["items"]
        if item["type"] == "playlist"
        and item["id"] != element["id"]
        and item["titre"].strip().casefold() == name.casefold()
    ][:COPIES]
    sizes = await asyncio.gather(*(size(item) for item in copies))
    best = max(range(len(copies)), key=sizes.__getitem__, default=None)
    if best is None or not sizes[best]:
        return None
    LOGGER.info("This playlist is empty for Sonos, playing another copy with the same name")
    return copies[best]


async def _find_playlist(
    coordinator: SonosCatalogueCoordinator, wanted: str, service: str | None
) -> tuple[str, dict[str, Any]]:
    """Chercher une playlist par son nom : les siennes d'abord, puis celles des services."""
    services = {
        key: catalogue
        # Le compte habituel d'abord : a nom egal, c'est sa playlist qui est lancee.
        for key, catalogue in sorted(coordinator.services.items(), key=lambda item: not item[1].default)
        if catalogue.key not in STATIONS_ONLY
        and (service is None or catalogue.key in PLAYLIST_SERVICES[service])
    }
    if not services:
        raise problem("service_not_enabled", ServiceValidationError)
    # Deja en memoire : une automatisation Amazon Music demarre sans attendre.
    if any(catalogue.key == AMAZON for catalogue in services.values()):
        known = [{"id": p["id"], "titre": p["nom"]} for p in coordinator.data or []]
        if match := _named(known, wanted):
            return AMAZON, match

    async def own(key: str, catalogue: Catalogue) -> list[dict[str, Any]]:
        return await coordinator.async_cached((key, "mes_playlists"), NAMES_KEPT, catalogue.own_playlists)

    async def public(key: str, catalogue: Catalogue) -> list[dict[str, Any]]:
        rows = await coordinator.async_cached(
            (key, "recherche", wanted), PAGE_KEPT, partial(catalogue.search, wanted)
        )
        return [item for row in rows for item in row["items"] if item["type"] == "playlist"]

    failure: SonosError | None = None
    for read in (own, public):
        answers = await asyncio.gather(*(read(k, c) for k, c in services.items()), return_exceptions=True)
        for key, answer in zip(services, answers, strict=True):
            if isinstance(answer, SonosError):
                failure = answer
            elif isinstance(answer, BaseException):
                raise answer
            elif match := _named(answer, wanted):
                return key, match
    if failure:
        raise problem("catalogue_unavailable", error=str(failure)) from failure
    raise problem("playlist_not_found", ServiceValidationError, name=wanted)


def _command(handler):
    """Verifier les droits, et transformer les pannes en messages lisibles par la carte."""

    @websocket_api.async_response
    async def wrapped(hass, connection, msg):
        asked = [*msg.get("enceintes", []), *([msg["enceinte"]] if "enceinte" in msg else [])]
        try:
            if any(not connection.user.permissions.check_entity(e, POLICY_CONTROL) for e in asked):
                raise problem("not_allowed")
            connection.send_result(msg["id"], await handler(hass, {**msg, "utilisateur": connection.user}))
            return
        except HomeAssistantError as err:
            found = err
        except SonosError as err:
            found = problem("catalogue_unavailable", error=str(err))
        connection.send_error(
            msg["id"],
            DOMAIN,
            str(found),
            translation_key=found.translation_key,
            translation_domain=found.translation_domain,
            translation_placeholders=found.translation_placeholders,
        )

    return wrapped


async def _ws_home(hass: HomeAssistant, msg: dict[str, Any]) -> dict[str, Any]:
    coordinator = _coordinator(hass)
    own = [
        {"type": "playlist", "id": p["id"], "titre": p["nom"], "artiste": "", "image": p["image"]}
        for p in coordinator.data or []
    ]
    allowed = _allowed(hass, msg["utilisateur"])
    return {
        "enceintes": [{"entity_id": k, "nom": v["nom"]} for k, v in allowed.items()],
        "restreint": len(allowed) < len(_speakers(hass)),
        "services": [
            {
                "id": catalogue.key,
                "nom": catalogue.name,
                "logo": coordinator.logos.get(catalogue.key, ""),
                "numero": player.service_number(catalogue.link),
                "rangees": [{"titre": "Your playlists", "items": own}]
                if catalogue.key == AMAZON and own
                else [],
                "comptes": [
                    {"id": c.id, "nom": c.nickname, "defaut": c.default}
                    for c in coordinator.services.values()
                    if c.key == catalogue.key and c.id != c.key
                ],
            }
            for catalogue in coordinator.services.values()
            if catalogue.default
        ],
    }


def _prepare(hass: HomeAssistant, coordinator: SonosCatalogueCoordinator, catalogue: Catalogue) -> None:
    """Lire en arriere-plan les dossiers d'un service, pour la recherche et les pochettes."""

    async def read() -> None:
        try:
            await coordinator.async_call(catalogue.prepare_search)
        except SonosError as err:
            LOGGER.debug("Folders not read in advance: %s", err)

    if catalogue.to_prepare:
        hass.async_create_background_task(read(), f"{DOMAIN} dossiers")


async def _ws_account(hass: HomeAssistant, msg: dict[str, Any]) -> dict[str, Any]:
    """Ecoutes recentes et favoris du compte Sonos, tous services confondus."""
    coordinator = _coordinator(hass)
    services = coordinator.services

    async def read(name: str, count: int) -> list[dict[str, Any]]:
        key = ("compte", name, *services)
        try:
            return await coordinator.async_cached(
                key, RECENT_KEPT, partial(account_items, services, name, count)
            )
        except SonosError as err:
            LOGGER.debug("Sonos account list %s unavailable: %s", name, err)
            return []  # facultatif : le reste de l'accueil s'affiche quand meme

    recent, favorites = await asyncio.gather(read("history", RECENT), read("favorites", 70))
    for key in {item["service"] for item in recent + favorites}:
        _prepare(hass, coordinator, services[key])
    return {"recents": recent, "favoris": favorites}


def _current(
    hass: HomeAssistant, coordinator: SonosCatalogueCoordinator, speaker: str
) -> tuple[Catalogue, str] | None:
    """Service et identifiant du titre en cours, s'il vient d'un service affiche."""
    state = hass.states.get(speaker)
    uri = str(state.attributes.get("media_content_id") or "") if state else ""
    parsed = player.parse_uri(uri)
    if not parsed:
        return None
    same = [c for c in coordinator.services.values() if player.service_number(c.link) == parsed[1]]
    account = player.uri_account(uri)
    source = next((c for c in same if c.account == account), None) or next(
        (c for c in same if c.default), None
    )
    return (source, parsed[0]) if source else None


async def _ws_art(hass: HomeAssistant, msg: dict[str, Any]) -> dict[str, Any]:
    """Pochette du titre en cours, quand celle de l'enceinte ne s'affiche pas."""
    coordinator = _coordinator(hass)
    _ip(hass, msg["enceinte"])
    current = _current(hass, coordinator, msg["enceinte"])
    if not current:
        return {"image": ""}
    source, track_id = current
    playing = hass.states.get(msg["enceinte"]).attributes
    words = " ".join(str(playing[k]) for k in ("media_title", "media_artist") if playing.get(k))
    try:
        image = await coordinator.async_cached(
            (source.id, "pochette", track_id), PAGE_KEPT, partial(source.artwork, track_id, words[:200])
        )
    except SonosError as err:
        LOGGER.debug("Artwork of the current track unavailable: %s", err)
        image = ""
    return {"image": image}


async def _ws_playing(hass: HomeAssistant, msg: dict[str, Any]) -> dict[str, Any]:
    """Ce que le menu du titre en cours peut proposer."""
    coordinator = _coordinator(hass)
    ip = _ip(hass, msg["enceinte"])
    found: dict[str, Any] = {"titre": None, "radio": None, "service": None}
    if current := _current(hass, coordinator, msg["enceinte"]):
        source, track_id = current
        try:
            details = await coordinator.async_cached(
                (source.id, "en_cours", track_id), PAGE_KEPT, partial(source.playing, track_id)
            )
            found = {**details, "service": source.id}
        except SonosError as err:
            LOGGER.debug("Details of the current track unavailable: %s", err)
    try:
        fade: bool | None = await hass.async_add_executor_job(player.crossfade, ip)
    except Exception as err:  # noqa: BLE001 - le menu s'ouvre sans cette ligne
        LOGGER.debug("Crossfade unavailable: %s", err)
        fade = None
    return {**found, "fondu": fade}


async def _ws_crossfade(hass: HomeAssistant, msg: dict[str, Any]) -> dict[str, Any]:
    fade = await _ask(hass, player.crossfade, _ip(hass, msg["enceinte"]), msg["actif"])
    if fade is None:
        raise problem("crossfade_unavailable")
    return {"fondu": fade}


async def _ws_seekable(hass: HomeAssistant, msg: dict[str, Any]) -> dict[str, Any]:
    return {"possible": await _ask(hass, player.can_seek, _ip(hass, msg["enceinte"]))}


async def _ws_discover(hass: HomeAssistant, msg: dict[str, Any]) -> dict[str, Any]:
    coordinator = _coordinator(hass)
    catalogue = _catalogue(coordinator, msg.get("service"))
    rows = await coordinator.async_cached((catalogue.id, "accueil"), HOME_KEPT, catalogue.home)
    _prepare(hass, coordinator, catalogue)
    return {"rangees": rows}


async def _ws_search(hass: HomeAssistant, msg: dict[str, Any]) -> dict[str, Any]:
    coordinator = _coordinator(hass)
    catalogue = _catalogue(coordinator, msg.get("service"))
    key = (catalogue.id, "recherche", msg["texte"].casefold())
    return {
        "rangees": await coordinator.async_cached(key, PAGE_KEPT, partial(catalogue.search, msg["texte"]))
    }


async def _ws_browse(hass: HomeAssistant, msg: dict[str, Any]) -> dict[str, Any]:
    coordinator = _coordinator(hass)
    catalogue = _catalogue(coordinator, msg.get("service"))
    key = (catalogue.id, msg["genre"], msg["objet"])
    return await coordinator.async_cached(
        key, PAGE_KEPT, partial(catalogue.browse, msg["genre"], msg["objet"])
    )


async def _ws_play(hass: HomeAssistant, msg: dict[str, Any]) -> dict[str, Any]:
    return {
        "titres": await async_play(
            hass,
            msg["enceintes"],
            msg["element"],
            msg["mode"],
            msg["aleatoire"],
            msg.get("debut"),
            msg.get("service", AMAZON),
        )
    }


async def _ask(hass: HomeAssistant, action: Any, *args: Any) -> Any:
    """Interroger une enceinte sans bloquer Home Assistant."""
    try:
        return await hass.async_add_executor_job(action, *args)
    except Exception as err:
        LOGGER.warning("Request refused by the speaker: %s", err)
        raise problem("speaker_silent", error=type(err).__name__) from err


def _ip(hass: HomeAssistant, entity_id: str) -> str:
    known = _speakers(hass)
    if entity_id not in known:
        raise problem("unknown_speaker", speakers=entity_id)
    return known[entity_id]["ip"]


def _packed(path: str) -> str:
    """Home Assistant decode l'adresse qu'il signe : la cacher en base64 la garde intacte."""
    return urlsafe_b64encode(path.encode()).decode().rstrip("=")


def _unpacked(text: str) -> str:
    try:
        return urlsafe_b64decode(text + "=" * (-len(text) % 4)).decode()
    except ValueError:
        return ""


async def _ws_queue(hass: HomeAssistant, msg: dict[str, Any]) -> dict[str, Any]:
    ip = _ip(hass, msg["enceinte"])
    queue = await _ask(hass, player.read_queue, ip, msg["debut"], msg["nombre"])
    for track in queue["titres"]:
        image = track["image"]
        if image.startswith(LOCAL_ART):
            # Une adresse locale ne s'affiche pas en HTTPS : elle passe par Home Assistant.
            track["cle"] = f"{msg['enceinte']}{image}"
            track["image"] = async_sign_path(
                hass, f"{ART_URL}/{msg['enceinte']}?u={_packed(image)}", timedelta(days=1)
            )
        elif not image.startswith("https://"):
            track["image"] = ""
    return queue


class QueueArtView(HomeAssistantView):
    """Pochettes que seule l'enceinte connait."""

    url = ART_URL + "/{entity_id}"
    name = "api:sonos_catalogue:pochette"

    def __init__(self, hass: HomeAssistant) -> None:
        self.hass = hass

    async def get(self, request: web.Request, entity_id: str) -> web.Response:
        if not request[KEY_HASS_USER].permissions.check_entity(entity_id, POLICY_READ):
            return web.Response(status=404)
        path = _unpacked(request.query.get("u", ""))
        speaker = _speakers(self.hass).get(entity_id)
        if not speaker or not path.startswith(LOCAL_ART):
            return web.Response(status=404)
        url = URL(f"http://{speaker['ip']}:1400{path}", encoded=True)
        try:
            async with asyncio.timeout(10):
                async with async_get_clientsession(self.hass).get(url) as answer:
                    kind = answer.content_type
                    if answer.status != 200 or not kind.startswith("image/"):
                        return web.Response(status=404)
                    body = await answer.read()
        except ClientError, TimeoutError:
            return web.Response(status=404)
        return web.Response(body=body, content_type=kind, headers={"Cache-Control": "private, max-age=86400"})


async def _ws_move(hass: HomeAssistant, msg: dict[str, Any]) -> dict[str, Any]:
    ip = _ip(hass, msg["enceinte"])
    if not await _ask(hass, player.move_track, ip, msg["de"], msg["vers"], msg["titre"]):
        raise problem("queue_changed")
    return {}


async def _ws_save_queue(hass: HomeAssistant, msg: dict[str, Any]) -> dict[str, Any]:
    await _ask(hass, player.save_queue, _ip(hass, msg["enceinte"]), msg["nom"].strip())
    return {}


async def _ws_sonos_playlists(hass: HomeAssistant, msg: dict[str, Any]) -> dict[str, Any]:
    known = _allowed(hass, msg["utilisateur"])
    if not known:
        return {"playlists": []}
    ip = next(iter(known.values()))["ip"]
    return {"playlists": await _ask(hass, player.sonos_playlists, ip)}


@callback
def async_register(hass: HomeAssistant) -> None:
    """Declarer les commandes et l'action."""
    hass.data[LAUNCHER] = Launcher(hass)
    hass.http.register_view(QueueArtView(hass))
    for name, handler, fields in (
        ("accueil", _ws_home, {}),
        ("playlists_sonos", _ws_sonos_playlists, {}),
        ("compte", _ws_account, {}),
        ("en_cours", _ws_playing, {vol.Required("enceinte"): cv.entity_id}),
        ("pochette", _ws_art, {vol.Required("enceinte"): cv.entity_id}),
        ("avance", _ws_seekable, {vol.Required("enceinte"): cv.entity_id}),
        ("fondu", _ws_crossfade, {vol.Required("enceinte"): cv.entity_id, vol.Required("actif"): bool}),
        (
            "file",
            _ws_queue,
            {
                vol.Required("enceinte"): cv.entity_id,
                vol.Optional("debut", default=0): vol.All(int, vol.Range(min=0)),
                vol.Optional("nombre", default=100): vol.All(int, vol.Range(min=1, max=500)),
            },
        ),
        (
            "deplacer",
            _ws_move,
            {
                vol.Required("enceinte"): cv.entity_id,
                vol.Required("de"): vol.All(int, vol.Range(min=0)),
                vol.Required("vers"): vol.All(int, vol.Range(min=0)),
                vol.Required("titre"): cv.string,
            },
        ),
        (
            "enregistrer_file",
            _ws_save_queue,
            {
                vol.Required("enceinte"): cv.entity_id,
                vol.Required("nom"): vol.All(cv.string, vol.Length(1, 80)),
            },
        ),
        ("decouvrir", _ws_discover, {}),
        ("recherche", _ws_search, {vol.Required("texte"): vol.All(cv.string, vol.Length(1, 200))}),
        (
            "contenu",
            _ws_browse,
            {
                vol.Required("genre"): vol.In(["playlist", "album", "artiste", "dossier"]),
                vol.Required("objet"): vol.All(cv.string, vol.Length(1, 500)),
            },
        ),
        (
            "lire",
            _ws_play,
            {
                vol.Required("enceintes"): vol.All(cv.entity_ids, vol.Length(min=1)),
                vol.Required("element"): ELEMENT,
                vol.Optional("mode", default="lire"): vol.In(MODES),
                vol.Optional("aleatoire", default=False): bool,
                vol.Optional("debut"): cv.string,
            },
        ),
    ):
        command = f"{DOMAIN}/{name}"
        schema = websocket_api.BASE_COMMAND_MESSAGE_SCHEMA.extend(
            {vol.Required("type"): command, vol.Optional("service"): cv.string, **fields}
        )
        websocket_api.async_register_command(hass, command, _command(handler), schema)

    async def at_volume(
        call: ServiceCall, element: dict[str, Any], mode: str, *args: Any, **kwargs: Any
    ) -> None:
        await async_play_at(
            hass,
            call.data["entity_id"],
            call.data.get("volume"),
            call.data["ramp"],
            partial(async_play, hass, call.data["entity_id"], element, mode, *args, **kwargs),
        )

    async def play(call: ServiceCall) -> None:
        element = ELEMENT(
            {
                "type": TYPES.get(call.data["type"], call.data["type"]),
                "id": call.data["id"],
                "titre": call.data["title"],
                "image": call.data["image"],
            }
        )
        await at_volume(call, element, "lire", call.data["shuffle"], service=call.data["service"])

    async def play_playlist(call: ServiceCall) -> None:
        wanted = call.data["playlist"]
        key, match = await _find_playlist(_coordinator(hass), wanted, call.data.get("service"))
        await at_volume(
            call,
            {"type": "playlist", "id": match["id"], "titre": match["titre"]},
            QUEUE_MODES[call.data["mode"]],
            call.data["shuffle"],
            service=key,
        )

    async def play_station(call: ServiceCall) -> None:
        coordinator = _coordinator(hass)
        wanted = call.data["station"]
        found: list[tuple[str, dict[str, Any]]] = []
        failure: SonosError | None = None
        # Un nom exact l'emporte ; sinon le premier resultat, Sonos Radio d'abord.
        for key in [k for k in STATIONS_ONLY if coordinator.find(k)] or [RADIO]:
            catalogue = _catalogue(coordinator, key)
            try:
                rows = await coordinator.async_call(partial(catalogue.search, wanted))
            except SonosError as err:
                failure = err
                continue
            items = [(key, item) for row in rows for item in row["items"] if item["type"] == "station"]
            exact = [i for i in items if i[1]["titre"].casefold() == wanted.casefold()]
            if exact:
                found = exact
                break
            found += items
        if not found and failure:
            raise problem("catalogue_unavailable", error=str(failure)) from failure
        if not found:
            raise problem("station_not_found", ServiceValidationError, name=wanted)
        key, station = found[0]
        await at_volume(call, station, "lire", service=key)

    for name, old_name, action, fields in (
        (
            "play",
            "lire",
            play,
            {
                vol.Required("type"): vol.In(["playlist", "album", "track", "station", "sonos_playlist"]),
                vol.Required("id"): vol.All(cv.string, vol.Length(min=1, max=500)),
                vol.Optional("service", default=AMAZON): cv.string,
                vol.Optional("title", default=""): cv.string,
                vol.Optional("image", default=""): cv.string,
                vol.Optional("shuffle", default=False): cv.boolean,
            },
        ),
        (
            "play_playlist",
            "lire_playlist",
            play_playlist,
            {
                vol.Required("playlist"): cv.string,
                vol.Optional("service"): vol.In(list(PLAYLIST_SERVICES)),
                vol.Optional("mode", default="play"): vol.In(list(QUEUE_MODES)),
                vol.Optional("shuffle", default=False): cv.boolean,
            },
        ),
        ("play_station", "lire_station", play_station, {vol.Required("station"): cv.string}),
    ):
        schema = vol.Schema({vol.Required("entity_id"): SPEAKERS, **fields, **VOLUME})
        hass.services.async_register(DOMAIN, name, _guarded(hass, action), schema)
        # Anciens noms, pour les automatisations ecrites avant la version 1.1.
        hass.services.async_register(DOMAIN, old_name, _guarded(hass, action), vol.All(_from_french, schema))
