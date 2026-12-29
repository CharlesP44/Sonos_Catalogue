"""Catalogues des services lies a Sonos, lus a travers play.sonos.com.

Les adresses sont celles qu'utilise le site lui-meme. La liste des systemes
suit l'API Control documentee : https://docs.sonos.com/docs/discover
"""

from __future__ import annotations

import asyncio
import base64
import json
import re
from typing import Any
from urllib.parse import quote, unquote

from .session import SonosError, SonosSession, SonosSessionExpired

AMAZON = "com.amazonmusic.sonos"
APPLE = "com.apple.sonos-music"
RADIO = "radio.sonos.sali"
SPOTIFY = "com.spotify.sonos.eu"
SPOTIFY_US = "com.spotify.sonos.us"
DEEZER = "com.deezer.sonos"
DEEZER_US = "com.deezer.sonos.us"
TUNEIN = "com.tunein.sonos"
# Services dont la lecture a ete verifiee sur de vraies enceintes.
SUPPORTED = {
    AMAZON: "Amazon Music",
    APPLE: "Apple Music",
    SPOTIFY: "Spotify",
    SPOTIFY_US: "Spotify",
    DEEZER: "Deezer",
    DEEZER_US: "Deezer",
    RADIO: "Sonos Radio",
    TUNEIN: "TuneIn",
}
STATIONS_ONLY = (RADIO, TUNEIN)
# Titres demandes d'abord, puis a chaque page. Apple decoupe ses listes en blocs
# de 100 et arrondit toute autre position au bloc suivant : il faut les respecter.
PAGES = {APPLE: (100, 100)} | dict.fromkeys((SPOTIFY, SPOTIFY_US, DEEZER, DEEZER_US), (10, 100))
DEFAULT_PAGES = (10, 50)
# Le compte Sonos lui-meme : historique et favoris, tous services confondus.
SONOS = "16751367"
RECENT = 50
PARALLEL = 4  # pages demandees en meme temps


# Noms simples pour les actions ; un compte americain a parfois un autre identifiant.
PLAYLIST_SERVICES = {
    "amazon_music": (AMAZON,),
    "apple_music": (APPLE,),
    "spotify": (SPOTIFY, SPOTIFY_US),
    "deezer": (DEEZER, DEEZER_US),
}


class NoService(SonosError):
    """Aucun service pris en charge n'est lie au systeme Sonos."""


async def linked_catalogues(session: SonosSession) -> dict[str, Catalogue]:
    """Un catalogue par service pris en charge et lie dans l'appli Sonos."""
    households = (await session.get("/api/control/households")).get("households") or []
    for household in households:
        linked = await session.get(
            f"/api/content/v1/households/{quote(household['id'], safe='')}/integrations/registrations"
        )
        found = {
            item["integration-id"]: Catalogue(
                session, household["id"], item, str(household.get("ownerLuid") or "")
            )
            for item in (linked if isinstance(linked, list) else [])
            if item.get("integration-id") in SUPPORTED
        }
        if found:
            return {key: found[key] for key in SUPPORTED if key in found}
    raise NoService("no supported service is linked to Sonos")


async def account_items(catalogues: dict[str, Catalogue], name: str, count: int) -> list[dict[str, Any]]:
    """Musiques du compte Sonos que les services actifs savent lire."""
    result: list[dict[str, Any]] = []
    seen = set()
    for item in await next(iter(catalogues.values())).account_list(name, count):
        source = next((c for c in catalogues.values() if c.owns(item)), None)
        found = _normalize([item]) if source else []
        if source and found and (source.key, found[0]["id"]) not in seen:
            seen.add((source.key, found[0]["id"]))
            result.append({**found[0], "service": source.key})
    return result


class Catalogue:
    """Recherche, bibliotheque et contenu des listes d'un service."""

    def __init__(
        self, session: SonosSession, household: str, registration: dict[str, Any], owner: str = ""
    ) -> None:
        self.session = session
        self.owner = owner
        self.key: str = registration["integration-id"]
        self.name = SUPPORTED[self.key]
        self.first_page, self.page = PAGES.get(self.key, DEFAULT_PAGES)
        self._household = household
        self._service = str(registration["service-id"])
        self._account = str(registration["account-id"])
        self._username = str(registration.get("username") or "")

    @property
    def link(self) -> dict[str, str]:
        """Ce que l'enceinte doit savoir du compte lie."""
        return {
            "key": self.key,
            "service": self._service,
            "account": self._account,
            "username": self._username,
        }

    async def account_list(self, name: str, count: int) -> list[dict[str, Any]]:
        """Liste du compte Sonos ("history" ou "favorites")."""
        if not self.owner:
            return []
        page = await self.session.get(
            f"/api/content/v1/households/{quote(self._household, safe='')}"
            f"/services/{SONOS}/accounts/{quote(self.owner, safe='')}/{name}?count={count}"
        )
        # Un favori enveloppe son contenu ; l'historique le donne directement.
        return [item.get("resource") or item for item in page.get("resources") or []]

    def owns(self, item: dict[str, Any]) -> bool:
        """Cet element vient-il de ce compte ?"""
        found = item.get("id") or {}
        return str(found.get("serviceId")) == self._service and str(found.get("accountId")) == self._account

    async def playing(self, track_id: str) -> dict[str, Any]:
        """Artiste, album et radio du titre en cours."""
        page = await self.session.get(f"{self._v2}/tracks/{quote(track_id, safe='')}/nowplaying")
        item = page.get("item") or {}
        found = next(iter(_normalize([item])), None)
        related = [
            {**action, "type": "ITEM_STATION", "title": item.get("title", ""), "images": item.get("images")}
            for action in item.get("customActions") or []
            if action.get("action") == "ACTION_PLAY_STATION"
        ]
        return {"titre": found, "radio": next(iter(_normalize(related)), None)}

    @property
    def _v2(self) -> str:
        return (
            f"/api/content/v2/households/{quote(self._household, safe='')}"
            f"/services/{self._service}/accounts/{self._account}"
        )

    async def playlists(self) -> list[dict[str, Any]]:
        """Playlists personnelles puis suivies."""
        if self.key != AMAZON:
            return []
        own, followed = await asyncio.gather(
            self._resources("containers", "library:playlists"),
            self._resources("containers", "library:playlists:followed"),
        )
        return [
            {"nom": item["titre"], "type": kind, "id": item["id"], "image": item["image"]}
            for kind, items in (("perso", own), ("suivie", followed))
            for item in _normalize(items)
            if item["type"] == "playlist"
        ]

    async def own_playlists(self) -> list[dict[str, Any]]:
        """Playlists de la bibliotheque, quel que soit le service. Une panne est signalee."""
        if self.key in STATIONS_ONLY:
            return []
        if self.key == AMAZON:
            return [{"id": p["id"], "titre": p["nom"]} for p in await self.playlists()]
        if self.key == APPLE:
            items = await self._apple_playlists(strict=True)
        else:
            items = await self._resources("containers", "playlists")
        return [item for item in _normalize(items) if item["type"] == "playlist"]

    async def home(self) -> list[dict[str, Any]]:
        """Rangees de la page d'accueil, hors playlists suivies."""
        if self.key in STATIONS_ONLY:
            page = await self.session.get(f"{self._v2}/containers/root/browse?muse2=true")
            rows = [
                {
                    "titre": section.get("title", ""),
                    "items": [i for i in _normalize(section.get("items")) if i["type"] == "station"],
                }
                for section in (page.get("sections") or {}).get("items") or []
            ]
            return [row for row in rows if row["items"]]
        page, own = await asyncio.gather(
            self.session.get(f"{self._v2}/containers/root/browse?muse2=true"),
            self._own_lists(),
        )
        rows = [
            {"titre": section.get("title", ""), "items": _normalize(section.get("items"))}
            for section in (page.get("sections") or {}).get("items") or []
            if "library%3Aplaylists%3Afollowed" not in section.get("id", "")
        ]
        for row in rows:
            row["items"] = [i for i in row["items"] if i["type"] in ("playlist", "album", "station")]
        rows = [row for row in rows if row["items"]]
        if mine := _normalize(own):
            if self.key == AMAZON:  # ses playlists sont deja dans la premiere rangee
                rows.insert(2, {"titre": "Your albums", "items": mine})
            else:
                rows.insert(0, {"titre": "Your playlists", "items": mine})
        return rows

    async def _own_lists(self) -> list[dict[str, Any]]:
        """Albums (Amazon) ou playlists (autres services) de la bibliotheque."""
        if self.key == AMAZON:
            return await self._resources("containers", "library:albums")
        if self.key == APPLE:
            return await self._apple_playlists()
        try:
            return await self._resources("containers", "playlists")
        except SonosSessionExpired:
            raise
        except SonosError:
            return []  # la bibliotheque ne doit pas empecher d'afficher le reste

    async def _apple_playlists(self, strict: bool = False) -> list[dict[str, Any]]:
        """Playlists de la bibliotheque Apple, rangees dans des sous-dossiers."""
        found: dict[str, dict[str, Any]] = {}
        folders = ["libraryfolder:f.4"]
        try:
            for folder in folders:
                for item in await self._resources("containers", folder):
                    resource = item.get("resource") or {}
                    object_id = unquote((resource.get("id") or {}).get("objectId", ""))
                    if resource.get("type") == "PLAYLIST":
                        found.setdefault(object_id, item)
                    elif object_id.startswith("libraryfolder:") and folder == folders[0]:
                        folders.append(object_id)
        except SonosSessionExpired:
            raise
        except SonosError:
            if strict:
                raise
            # la bibliotheque ne doit pas empecher d'afficher le reste
        return list(found.values())

    async def search(self, query: str) -> list[dict[str, Any]]:
        """Chercher dans tout le service."""
        result = await self.session.get(
            f"/api/content/v1/households/{quote(self._household, safe='')}"
            f"/services/{self._service}/accounts/{self._account}"
            f"/search?query={quote(query, safe='')}&count=20"
        )
        names = (
            {"PROGRAMS": "Stations", "STREAMS": "Stations"}
            if self.key in STATIONS_ONLY
            else {
                "ARTISTS": "Artists",
                "TRACKS": "Tracks",
                "ALBUMS": "Albums",
                "PLAYLISTS": "Playlists",
                "PROGRAMS": "Stations",
            }
        )
        order = [k for k in result.get("resourceOrder") or names if k in names]
        rows = [
            {"titre": names[k], "items": _normalize((result.get(k) or {}).get("resources"))} for k in order
        ]
        return [row for row in rows if row["items"]]

    async def browse(self, kind: str, object_id: str) -> dict[str, Any]:
        """Contenu d'une playlist, d'un album ou d'un artiste."""
        if kind != "artiste":
            return {"titres": await self.tracks(kind, object_id), "rangees": []}
        page = await self.session.get(f"{self._v2}/artists/{quote(object_id, safe='')}/browse?muse2=true")
        raw = [
            item
            for section in (page.get("sections") or {}).get("items") or []
            for item in section.get("items") or []
        ]
        rows = [{"titre": "Highlights", "items": _normalize(raw)}]
        for item in raw:
            container = unquote(item.get("resource", {}).get("id", {}).get("objectId", ""))
            if container.endswith(("/releases", "/related-artists")) or ARTIST_LISTS.match(container):
                try:
                    found = _normalize(await self._resources("containers", container, 50))
                except SonosSessionExpired:
                    raise
                except SonosError:
                    continue
                rows.append({"titre": item.get("title", ""), "items": found})
        return {"titres": [], "rangees": [row for row in rows if row["items"]]}

    async def tracks(self, kind: str, object_id: str) -> list[dict[str, Any]]:
        """Titres jouables d'une playlist ou d'un album."""
        if kind == "album":
            page = await self.session.get(f"{self._v2}/albums/{quote(object_id, safe='')}/browse?muse2=true")
            items = _normalize((page.get("tracks") or {}).get("items"))
            for item in items:
                item["album"] = item["album"] or page.get("title", "")
        else:
            items = _normalize(await self._resources("playlists", object_id))
        return [item for item in items if item["type"] == "titre"]

    async def tracks_page(
        self, kind: str, object_id: str, offset: int, count: int
    ) -> tuple[list[dict[str, Any]], int, int]:
        """Une page de titres : (titres jouables, position suivante, total)."""
        if kind == "album":
            tracks = await self.tracks(kind, object_id)
            return tracks, len(tracks), len(tracks)
        page = await self.session.get(
            f"{self._v2}/playlists/{quote(object_id, safe='')}"
            f"/resources?count={count}&offset={offset}&muse2=true"
        )
        raw = page.get("items") or []
        after = offset + len(raw)
        # Une page vide marque la fin, quel que soit le total annonce.
        total = min(int(page.get("total") or 0), 500) if raw else after
        return [t for t in _normalize(raw) if t["type"] == "titre"], after, total

    async def _resources(self, collection: str, object_id: str, limit: int = 500) -> list[dict[str, Any]]:
        async def read(offset: int) -> tuple[list[dict[str, Any]], int]:
            page = await self.session.get(
                f"{self._v2}/{collection}/{quote(object_id, safe='')}"
                f"/resources?count={self.page}&offset={offset}&muse2=true"
            )
            return page.get("items") or [], int(page.get("total") or 0)

        items, total = await read(0)
        total = min(total, limit)
        if len(items) == self.page and total > self.page:
            # La suite d'un seul coup, quatre pages a la fois.
            offsets = list(range(self.page, total, self.page))
            for index in range(0, len(offsets), PARALLEL):
                pages = await asyncio.gather(*(read(o) for o in offsets[index : index + PARALLEL]))
                items += [item for batch, _ in pages for item in batch]
            return items[:limit]
        while items and len(items) < total:
            batch, _ = await read(len(items))
            if not batch:
                break
            items += batch
        return items[:limit]


KINDS = {
    "PLAYLIST": "playlist",
    "ALBUM": "album",
    "ARTIST": "artiste",
    "TRACK": "titre",
    "PROGRAM": "station",
    "STREAM": "station",
}
# Les episodes de podcast sont aussi des "TRACK", mais se lisent autrement.
TRACKS = re.compile(r".*:track:|song:|tr(-flac)?:\d")
# Stations lisibles : Sonos Radio, TuneIn, Deezer et Spotify. Les autres ont un format inconnu.
STATIONS = re.compile(r"sonos:|s\d+$|flow(-|$)|radio-(artist|track)-\d|spotify:(artist|track)Radio:")
# Discographie, playlists et artistes proches d'un artiste Deezer.
ARTIST_LISTS = re.compile(r"(albums|playlists|related)-artist-\d+$")


def _normalize(items: list[dict[str, Any]] | None) -> list[dict[str, Any]]:
    """Ramener les deux formats de Sonos a un seul."""
    result = []
    for item in items or []:
        raw_type = str(item.get("type", "")).removeprefix("ITEM_")
        if raw_type == "STATION":  # programme Sonos ou radio en direct
            raw_type = (item.get("resource") or {}).get("type", "")
        kind = KINDS.get(raw_type)
        raw_id = item.get("id")
        if not isinstance(raw_id, dict):
            raw_id = (item.get("resource") or {}).get("id") or {}
        object_id = unquote(raw_id.get("objectId", ""))
        if not kind or not object_id or (kind == "titre" and not TRACKS.match(object_id)):
            continue
        if kind in ("titre", "playlist") and "ACTION_PLAY" not in (item.get("actions") or ["ACTION_PLAY"]):
            continue
        if kind == "station" and not STATIONS.match(object_id):
            continue
        images = item.get("images") or {}
        image = images.get("tile1x1") if isinstance(images, dict) else (images[0] or {}).get("url")
        extra = _defaults(item.get("defaults") or (item.get("resource") or {}).get("defaults"))
        artists = ", ".join(a["name"] for a in item.get("artists") or [] if a.get("name"))
        in_album = extra.get("containerType") == "ALBUM"
        result.append(
            {
                "type": kind,
                "id": object_id,
                "titre": item.get("title") or item.get("name") or "",
                "artiste": artists or item.get("subtitle") or "",
                "album": extra.get("containerName", "") if in_album else "",
                "image": (image or extra.get("imageUrl") or "").replace("___SL", "_SL").replace("___.", "_."),
                "duree": int(float(item.get("duration") or extra.get("durationMs", 0) / 1000 or 0)),
            }
            | (
                {
                    "artiste_id": extra.get("artistId") or "",
                    "album_id": (extra.get("containerId") or "") if in_album else "",
                }
                if kind == "titre"
                else {}
            )
        )
    return result


def _defaults(value: str | None) -> dict[str, Any]:
    if not value:
        return {}
    try:
        found = json.loads(base64.urlsafe_b64decode(value + "=" * (-len(value) % 4)))
    except ValueError:
        return {}
    return found if isinstance(found, dict) else {}
