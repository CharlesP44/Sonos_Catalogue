"""Diagnostic a joindre a un signalement : la forme des reponses de Sonos, jamais leur contenu.

Tout est masque par defaut. Seuls sortent les noms de champs, les types, les longueurs
de listes, et quelques valeurs techniques reconnues (PLAYLIST, com.spotify.sonos.eu...).

Le fichier vient de Configurer > Diagnostic. Ce module ne s'appelle pas "diagnostics" expres :
Home Assistant proposerait alors son propre fichier, avec la liste de toutes les integrations.
"""

from __future__ import annotations

import asyncio
from collections.abc import Iterable
from http import HTTPStatus
import json
import re
from typing import Any
from urllib.parse import quote, unquote

from aiohttp import web

from homeassistant.components.http import KEY_HASS, KEY_HASS_USER, HomeAssistantView
from homeassistant.const import CONF_PASSWORD, __version__ as HA_VERSION
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers import device_registry as dr, entity_registry as er
from homeassistant.loader import async_get_integration

from .catalogue import PARALLEL, SONOS, SUPPORTED, _defaults
from .const import CONF_OFFERED, CONF_SERVICES, DOMAIN
from .coordinator import SonosCatalogueCoordinator, SonosCatalogueEntry
from .player import service_number
from .session import SonosError

FILE = f"{DOMAIN}_diagnostics.json"
URL = f"/api/{DOMAIN}/{FILE}"
HIDDEN = "**HIDDEN**"
WAIT = 20  # secondes au plus par reponse
MAX_DEPTH = 12
KINDS_SHOWN = 12  # formes differentes gardees par liste
FOLDERS = 6  # dossiers ouverts au plus par service inconnu
FOLDER_DEPTH = 3
QUERY = "love"  # recherche neutre, identique pour tout le monde

FIELD = re.compile(r"[A-Za-z$][A-Za-z_-]{0,39}(\dx\d|\d)?")
CONSTANT = re.compile(r"[A-Z]+(_[A-Z0-9]+)*")
ERROR_CODE = re.compile(r"[A-Z]+(_[A-Z0-9]+)*|(Client|Server)(\.[A-Za-z]+)+|\d{1,6}")
SERVICE = re.compile(r"[a-z][a-z-]*(\.[a-z][a-z0-9-]*){1,5}")
EMAIL = re.compile(r"[^\s@]+@[^\s@]+")
# Champs dont la valeur est une constante de Sonos, sans rien de personnel.
CONSTANTS = {"type", "action", "actions", "containerType", "resourceOrder"}
# Ce qui se lance : inutile d'ouvrir d'autres dossiers une fois trouve. Un programme ne suffit
# pas : Plex en met sur son accueil, a cote des dossiers de la bibliotheque.
PLAYABLE = {"ALBUM", "PLAYLIST", "STREAM", "TRACK"}
# Champs qui portent un identifiant : on garde seulement son format.
IDENTIFIERS = {"objectId", "containerId", "artistId", "albumId"}
WORDS = set(
    "album albums artist artists asin catalog category channel collection container episode favorite favorites flac flow "
    "followed genre library libraryfolder libraryplaylist music playlist playlists podcast program radio "
    "related releases root show song songs sonos spotify station stations stream tag tr track tracks user "
    "artistradio trackradio".split()
)


class ReportView(HomeAssistantView):
    """Le fichier a telecharger, reserve aux administrateurs."""

    url = URL
    name = f"api:{DOMAIN}:diagnostics"

    async def get(self, request: web.Request) -> web.Response:
        """Le fabriquer au moment du telechargement."""
        if not request[KEY_HASS_USER].is_admin:
            return self.json_message("Administrators only", HTTPStatus.FORBIDDEN)
        hass = request.app[KEY_HASS]
        entries = hass.config_entries.async_entries(DOMAIN)
        if not entries:
            return self.json_message("Sonos Catalogue is not set up", HTTPStatus.NOT_FOUND)
        report = await async_report(hass, entries[0])
        return web.Response(
            text=json.dumps(report, indent=2, ensure_ascii=False, default=str),
            content_type="application/json",
            headers={"Content-Disposition": f'attachment; filename="{FILE}"', "Cache-Control": "no-store"},
        )


async def async_report(hass: HomeAssistant, entry: SonosCatalogueEntry) -> dict[str, Any]:
    """Tout ce qui aide a comprendre une panne ou un service inconnu."""
    result: dict[str, Any] = {
        "version": str((await async_get_integration(hass, DOMAIN)).version),
        "home_assistant": HA_VERSION,
        "state": entry.state.value,
        "password_kept": CONF_PASSWORD in entry.data,
        "chosen_services": entry.options.get(CONF_SERVICES),
        "offered_services": entry.options.get(CONF_OFFERED),
        "speakers": _speaker_models(hass),
    }
    secrets = {str(value) for value in entry.data.values()}
    coordinator = getattr(entry, "runtime_data", None)
    if isinstance(coordinator, SonosCatalogueCoordinator):
        secrets.update(coordinator.session.export()["cookies"].values())
        result |= {
            "connected": coordinator.last_update_success,
            "session_end": coordinator.session.ends_at,
            "history": coordinator.stats,
            "active_services": [catalogue.key for catalogue in coordinator.services.values()],
            "answers": await _answers(coordinator, secrets),
        }
    return _censor(result, _forms(secrets))


@callback
def _speaker_models(hass: HomeAssistant) -> list[dict[str, Any]]:
    """Modele et version des enceintes, sans leur nom, leur piece ni leur adresse."""
    devices = {
        entity.device_id
        for entity in er.async_get(hass).entities.values()
        if entity.platform == "sonos" and entity.domain == "media_player" and entity.device_id
    }
    found = [device for item in devices if (device := dr.async_get(hass).async_get(item))]
    return sorted(
        ({"model": device.model, "software": device.sw_version} for device in found),
        key=lambda speaker: str(speaker["model"]),
    )


async def _answers(coordinator: SonosCatalogueCoordinator, secrets: set[str]) -> dict[str, Any]:
    """Interroger chaque service lie, meme non pris en charge."""
    limit = asyncio.Semaphore(PARALLEL)

    async def ask(path: str) -> tuple[Any, dict[str, Any]]:
        """La reponse, et ce qu'on peut en montrer."""
        try:
            async with limit, asyncio.timeout(WAIT):
                answer = await coordinator.session.get(path)
        except SonosError as err:
            return None, {"error": str(err)}
        except TimeoutError:
            return None, {"error": "no answer in time"}
        return answer, {"structure": shape(answer)}

    async def read(paths: dict[str, str]) -> dict[str, Any]:
        found = await asyncio.gather(*(ask(path) for path in paths.values()))
        return {name: shown for name, (_, shown) in zip(paths, found, strict=True)}

    async def open_folders(place: str, home: Any, pages: list[Any]) -> list[dict[str, Any]]:
        """Descendre dans les dossiers d'un service inconnu, jusqu'a quelque chose qui se lance."""
        pages.append(home)
        if _has_playable(home):
            return []
        opened: list[dict[str, Any]] = []
        waiting = [(folder, 1) for folder in _folders(home)]
        seen = {"root"}
        while waiting and len(opened) < FOLDERS:
            folder, level = waiting.pop(0)
            if folder in seen:
                continue
            seen.add(folder)
            where = f"/api/content/v2/{place}/containers/{quote(folder, safe='')}"
            page, shown = await ask(f"{where}/resources?count=20&offset=0&muse2=true")
            found = {"id": f"id: {_pattern(folder)}", "level": level, "resources": shown}
            if not _items(page):
                page, found["browse"] = await ask(f"{where}/browse?muse2=true")
            opened.append(found)
            pages.append(page)
            if _has_playable(page):
                break
            if level < FOLDER_DEPTH:
                # Le contenu de ce dossier d'abord, puis les dossiers voisins.
                waiting = [(inside, level + 1) for inside in _folders(page)] + waiting
        return opened

    async def open_lists(place: str, pages: list[Any]) -> dict[str, Any]:
        """Les titres du premier album et de la premiere playlist rencontres."""
        paths: dict[str, str] = {}
        for resource in (_resource(item) for page in pages for item in _items(page)):
            identifier = resource["id"].get("objectId") if isinstance(resource.get("id"), dict) else None
            if not isinstance(identifier, str) or not identifier:
                continue
            name = quote(unquote(identifier), safe="")
            if resource.get("type") == "ALBUM":
                paths.setdefault("album", f"/api/content/v2/{place}/albums/{name}/browse?muse2=true")
            elif resource.get("type") == "PLAYLIST":
                paths.setdefault(
                    "playlist",
                    f"/api/content/v2/{place}/playlists/{name}/resources?count=20&offset=0&muse2=true",
                )
        return await read(paths)

    async def household(item: dict[str, Any]) -> dict[str, Any]:
        identifier, owner = str(item.get("id") or ""), str(item.get("ownerLuid") or "")
        secrets.update((identifier, owner))
        where = f"households/{quote(identifier, safe='')}"
        linked, shown = await ask(f"/api/content/v1/{where}/integrations/registrations")
        linked = [x for x in linked if isinstance(x, dict)] if isinstance(linked, list) else []
        for registration in linked:
            secrets.update(
                str(value) for key, value in registration.items() if key in ("account-id", "username")
            )

        async def service(registration: dict[str, Any]) -> dict[str, Any]:
            key = str(registration.get("integration-id") or "")
            number = str(registration.get("service-id") or "")
            account = quote(str(registration.get("account-id") or ""), safe="")
            place = f"{where}/services/{quote(number, safe='')}/accounts/{account}"
            supported = key in SUPPORTED
            (home, home_shown), (_, search_shown) = await asyncio.gather(
                ask(f"/api/content/v2/{place}/containers/root/browse?muse2=true"),
                ask(f"/api/content/v1/{place}/search?query={QUERY}&count=5"),
            )
            answers: dict[str, Any] = {"home": home_shown, "search": search_shown}
            if not supported:
                # La recherche de l'onglet "Tout" de Sonos repond parfois quand celle du service refuse.
                found, answers["search_all"] = await ask(
                    f"/api/content/v1/{where}/search?query={QUERY}&services={quote(number, safe='')}&count=5"
                )
                pages: list[Any] = []
                answers["folders"] = await open_folders(place, home, pages)
                answers["lists"] = await open_lists(place, [*pages, *_found(found)])
            return {
                "service": key if SERVICE.fullmatch(key) else HIDDEN,
                "service_id": int(number) if number.isdecimal() else None,
                "speaker_service_id": service_number({"service": number}) if number.isdecimal() else None,
                "supported": supported,
                "answers": answers,
            }

        lists = f"/api/content/v1/{where}/services/{SONOS}/accounts/{quote(owner, safe='')}"
        account, services = await asyncio.gather(
            read({name: f"{lists}/{name}?count=20" for name in ("history", "favorites")} if owner else {}),
            asyncio.gather(*(service(registration) for registration in linked)),
        )
        return {"registrations": shown, "account": account, "services": services}

    systems, shown = await ask("/api/control/households")
    systems = systems.get("households") if isinstance(systems, dict) else None
    systems = [x for x in systems if isinstance(x, dict)] if isinstance(systems, list) else []
    return {
        "households": shown,
        "systems": await asyncio.gather(*(household(item) for item in systems)),
    }


def _items(page: Any) -> list[dict[str, Any]]:
    """Les elements d'une page, ranges par sections ou non."""
    if not isinstance(page, dict):
        return []
    sections = page.get("sections")
    blocks = [page, *(_dicts(sections.get("items")) if isinstance(sections, dict) else [])]
    return [item for block in blocks for item in _dicts(block.get("items"))]


def _found(answer: Any) -> list[dict[str, Any]]:
    """Resultats de la recherche generale, presentes comme des pages."""
    services = answer.get("services") if isinstance(answer, dict) else None
    return [{"items": service.get("resources")} for service in _dicts(services)]


def _dicts(value: Any) -> list[dict[str, Any]]:
    return [x for x in value if isinstance(x, dict)] if isinstance(value, list) else []


def _resource(item: dict[str, Any]) -> dict[str, Any]:
    inside = item.get("resource")
    return inside if isinstance(inside, dict) else item


def _has_playable(page: Any) -> bool:
    return any(_resource(item).get("type") in PLAYABLE for item in _items(page))


def _folders(page: Any) -> list[str]:
    """Identifiants des dossiers d'une page."""
    found = [_resource(item) for item in _items(page)]
    ids = [
        x["id"].get("objectId")
        for x in found
        if x.get("type") == "CONTAINER" and isinstance(x.get("id"), dict)
    ]
    return [unquote(x) for x in ids if isinstance(x, str) and x]


def shape(value: Any, field: str = "", depth: int = 0) -> Any:
    """Forme d'une reponse : noms de champs et types, sans les valeurs."""
    if depth > MAX_DEPTH:
        return "..."
    if isinstance(value, dict):
        result: dict[str, Any] = {}
        for name, item in value.items():
            known = FIELD.fullmatch(str(name)) is not None
            found = shape(item, str(name) if known else "", depth + 1)
            label = str(name) if known else HIDDEN
            result[label] = _merge(result[label], found) if label in result else found
        return result
    if isinstance(value, list):
        return {"count": len(value), "items": _kinds(value, field, depth)}
    if isinstance(value, str):
        return _text(value, field, depth)
    if field == "errorCode" and type(value) is int and abs(value) < 1_000_000:
        return value
    return type(value).__name__ if value is not None else "null"


def _kinds(values: list[Any], field: str, depth: int) -> list[Any]:
    """Une forme par type d'element : inutile de repeter cent titres identiques."""
    kinds: dict[str, Any] = {}
    for value in values:
        found = shape(value, field, depth + 1)
        kind = str(found.get("type")) if isinstance(found, dict) else str(found)
        if kind in kinds:
            kinds[kind] = _merge(kinds[kind], found)
        elif len(kinds) < KINDS_SHOWN:
            kinds[kind] = found
    return list(kinds.values())


def _merge(first: Any, second: Any) -> Any:
    """Completer une forme avec les champs vus ailleurs."""
    if isinstance(first, dict) and isinstance(second, dict):
        return first | {k: _merge(first[k], v) if k in first else v for k, v in second.items()}
    return first


def _text(value: str, field: str, depth: int) -> Any:
    if not value:
        return "empty text"
    if field in CONSTANTS and CONSTANT.fullmatch(value):
        return value
    if field == "errorCode" and ERROR_CODE.fullmatch(value):
        return value
    if field == "integration-id" and SERVICE.fullmatch(value):
        return value
    if field in IDENTIFIERS:
        return f"id: {_pattern(value)}"
    if field == "defaults" and (inside := _defaults(value)):
        return {"decoded": shape(inside, "", depth + 1)}
    return "url" if value.startswith(("http://", "https://")) else "text"


def _pattern(identifier: str) -> str:
    """Format d'un identifiant : "spotify:track:6si7" devient "spotify:track:x"."""

    def hide(found: re.Match[str]) -> str:
        part = found[0]
        if part.lower() in WORDS:
            return part
        if re.fullmatch(r"s\d+", part):  # station TuneIn
            return "s#"
        return "#" if part.isdecimal() else "x"

    return re.sub(r"[^\W_]+", hide, unquote(identifier))[:80]


def _forms(secrets: Iterable[str]) -> list[str]:
    """Chaque secret, tel quel et encode dans une adresse. Trop court, il masquerait tout."""
    found = {form for s in secrets for form in (s, quote(s, safe=""), unquote(s)) if len(form) >= 4}
    return sorted(found, key=len, reverse=True)


def _censor(value: Any, secrets: list[str]) -> Any:
    """Derniere barriere : rien de connu ne doit rester, meme dans un message d'erreur."""
    if isinstance(value, dict):
        return {_censor(k, secrets): _censor(v, secrets) for k, v in value.items()}
    if isinstance(value, list | tuple):
        return [_censor(v, secrets) for v in value]
    if isinstance(value, str):
        for secret in secrets:
            value = value.replace(secret, HIDDEN)
        # Un identifiant est deja reduit a son format : un "@" n'y est pas une adresse.
        return value if value.startswith("id: ") else EMAIL.sub(HIDDEN, value)
    return value
