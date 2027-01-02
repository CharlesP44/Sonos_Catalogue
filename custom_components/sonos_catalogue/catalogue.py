"""Catalogues des services lies a Sonos, lus a travers play.sonos.com.

Les adresses sont celles qu'utilise le site lui-meme. La liste des systemes
suit l'API Control documentee : https://docs.sonos.com/docs/discover
"""

from __future__ import annotations

import asyncio
import base64
import json
import re
from time import monotonic
from typing import Any
import unicodedata
from urllib.parse import quote, unquote

from .const import LOGGER
from .session import SonosError, SonosSession, SonosSessionExpired

AMAZON = "com.amazonmusic.sonos"
APPLE = "com.apple.sonos-music"
RADIO = "radio.sonos.sali"
SPOTIFY = "com.spotify.sonos.eu"
SPOTIFY_US = "com.spotify.sonos.us"
DEEZER = "com.deezer.sonos"
DEEZER_US = "com.deezer.sonos.us"
TUNEIN = "com.tunein.sonos"
CALM = "com.calmradio.api.sonos"
YOUSEE = "dk.yousee.sonos"
IHEART = "com.iheart.sonos"
ROVA = "io.radioapi.sonos"
PLEX = "tv.plex.sonos"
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
    CALM: "Calm Radio",
    YOUSEE: "YouSee",
    IHEART: "iHeartRadio",
    ROVA: "Rova",
    PLEX: "Plex",
}
STATIONS_ONLY = (RADIO, TUNEIN, CALM, IHEART, ROVA)
# Services ranges en dossiers : leur accueil n'est qu'une liste de categories.
FOLDERS = (CALM, YOUSEE, IHEART, ROVA, PLEX)
# Le dossier qui contient les radios, quand l'accueil propose aussi des podcasts.
FIRST_FOLDER = {ROVA: "root:radio"}
# Services sans podcast : tous leurs titres sont de la musique, quel que soit leur identifiant.
MUSIC_ONLY = (YOUSEE, PLEX)
# Services que Sonos ne sait pas chercher : la recherche se fait dans leurs dossiers.
NOT_SEARCHABLE = (CALM, ROVA)
# Titres demandes d'abord, puis a chaque page. Apple decoupe ses listes en blocs
# de 100 et arrondit toute autre position au bloc suivant : il faut les respecter.
PAGES = {APPLE: (100, 100)} | dict.fromkeys((SPOTIFY, SPOTIFY_US, DEEZER, DEEZER_US), (10, 100))
DEFAULT_PAGES = (10, 50)
# Le compte Sonos lui-meme : historique et favoris, tous services confondus.
SONOS = "16751367"
RECENT = 50
PARALLEL = 4  # pages demandees en meme temps
FOLDER_LEVELS = 3  # profondeur lue pour chercher dans les dossiers
FOLDER_LIMIT = 100  # dossiers lus au plus
CONTENT_KEPT = 21600  # secondes pendant lesquelles la liste des stations est gardee
PARTIAL_KEPT = 60  # la meme, quand un dossier n'a pas repondu
FOUND_LIMIT = 50
ROW_LIMIT = 50  # elements montres par dossier sur l'accueil
LIST_LIMIT = 500  # titres lus au plus dans une liste


# Noms simples pour les actions ; un compte americain a parfois un autre identifiant.
PLAYLIST_SERVICES = {
    "amazon_music": (AMAZON,),
    "apple_music": (APPLE,),
    "spotify": (SPOTIFY, SPOTIFY_US),
    "deezer": (DEEZER, DEEZER_US),
    "yousee": (YOUSEE,),
    "plex": (PLEX,),
}


class NoService(SonosError):
    """Aucun service pris en charge n'est lie au systeme Sonos."""


def service_key(service: str) -> str:
    """Le service, sans le compte : "com.apple.sonos-music@4" devient "com.apple.sonos-music"."""
    return service.partition("@")[0]


async def linked_catalogues(session: SonosSession) -> dict[str, Catalogue]:
    """Un catalogue par compte lie dans l'appli Sonos, pour les services pris en charge.

    Le nom du service suffit quand il n'a qu'un compte ; sinon le numero du compte s'y ajoute.
    """
    households = (await session.get("/api/control/households")).get("households") or []
    for household in households:
        linked = await session.get(
            f"/api/content/v1/households/{quote(household['id'], safe='')}/integrations/registrations"
        )
        found: dict[str, dict[str, Catalogue]] = {}
        for item in linked if isinstance(linked, list) else []:
            if item.get("integration-id") in SUPPORTED:
                catalogue = Catalogue(session, household["id"], item, str(household.get("ownerLuid") or ""))
                found.setdefault(catalogue.key, {})[catalogue.account] = catalogue
        if found:
            return {
                c.id: c for key in SUPPORTED if key in found for c in _accounts(list(found[key].values()))
            }
    raise NoService("no supported service is linked to Sonos")


def _accounts(catalogues: list[Catalogue]) -> list[Catalogue]:
    """Les comptes d'un service, toujours dans le meme ordre, chacun avec sa propre adresse."""
    if len(catalogues) < 2:
        return catalogues
    # Le nom du service seul designe le dernier, comme avant la 1.5.0 : ce qui est deja enregistre ne change pas.
    for catalogue in catalogues:
        catalogue.default = catalogue is catalogues[-1]
        catalogue.id = f"{catalogue.key}@{catalogue.account}"
    names = [c.nickname.casefold() for c in catalogues]
    for catalogue in catalogues:
        # Un surnom en double, ou qui montre une adresse e-mail, est remplace par un numero dans les cartes.
        if names.count(catalogue.nickname.casefold()) > 1 or "@" in catalogue.nickname:
            catalogue.nickname = ""
    return sorted(catalogues, key=lambda c: (len(c.account), c.account))


async def account_items(catalogues: dict[str, Catalogue], name: str, count: int) -> list[dict[str, Any]]:
    """Musiques du compte Sonos que les services actifs savent lire."""
    result: list[dict[str, Any]] = []
    seen = set()
    for item in await next(iter(catalogues.values())).account_list(name, count):
        source = next((c for c in catalogues.values() if c.owns(item)), None)
        found = source.clean([item]) if source else []
        if source and found and (source.id, found[0]["id"]) not in seen:
            seen.add((source.id, found[0]["id"]))
            result.append({**found[0], **source.known(found[0]), "service": source.id})
    return result


class Catalogue:
    """Recherche, bibliotheque et contenu des listes d'un service."""

    def __init__(
        self, session: SonosSession, household: str, registration: dict[str, Any], owner: str = ""
    ) -> None:
        self.session = session
        self.owner = owner
        self.key: str = registration["integration-id"]
        self.id = self.key  # avec le numero du compte, quand le service en a plusieurs
        self.default = True  # celui que designe le nom du service seul
        self.nickname = str(registration.get("nickname") or "").strip()
        self.name = SUPPORTED[self.key]
        self.first_page, self.page = PAGES.get(self.key, DEFAULT_PAGES)
        self._household = household
        self._service = str(registration["service-id"])
        self.account = str(registration["account-id"])
        self._username = str(registration.get("username") or "")
        self._content: tuple[float, list[dict[str, Any]]] | None = None
        self._content_lock = asyncio.Lock()
        self._failures = 0  # dossiers qui n'ont pas repondu

    @property
    def link(self) -> dict[str, str]:
        """Ce que l'enceinte doit savoir du compte lie."""
        return {
            "key": self.key,
            "service": self._service,
            "account": self.account,
            "username": self._username,
            "several": "1" if self.id != self.key else "",
        }

    def clean(self, items: list[dict[str, Any]] | None, folders: bool = False) -> list[dict[str, Any]]:
        """Elements jouables de ce service, et ses dossiers sur demande."""
        return _normalize(items, folders, self.key in MUSIC_ONLY)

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
        return str(found.get("serviceId")) == self._service and str(found.get("accountId")) == self.account

    async def playing(self, track_id: str) -> dict[str, Any]:
        """Artiste, album et radio du titre en cours."""
        page = await self.session.get(f"{self._v2}/tracks/{quote(track_id, safe='')}/nowplaying")
        item = page.get("item") or {}
        found = next(iter(self.clean([item])), None)
        related = [
            {**action, "type": "ITEM_STATION", "title": item.get("title", ""), "images": item.get("images")}
            for action in item.get("customActions") or []
            if action.get("action") == "ACTION_PLAY_STATION"
        ]
        return {"titre": found, "radio": next(iter(self.clean(related)), None)}

    async def artwork(self, track_id: str, words: str) -> str:
        """Pochette d'un titre que l'enceinte ne sait pas fournir : sa page, sinon la recherche."""
        try:
            found = (await self.playing(track_id))["titre"]
            if found and found["image"]:
                return found["image"]
        except SonosSessionExpired:
            raise
        except SonosError as err:
            LOGGER.debug("No page for the current track: %s", err)
        rows = await self.search(words) if words else []
        items = [item for row in rows for item in row["items"]]
        return next((i["image"] for i in items if i["type"] == "titre" and i["id"] == track_id), "")

    @property
    def _v2(self) -> str:
        return (
            f"/api/content/v2/households/{quote(self._household, safe='')}"
            f"/services/{self._service}/accounts/{self.account}"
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
            for item in self.clean(items)
            if item["type"] == "playlist"
        ]

    async def own_playlists(self) -> list[dict[str, Any]]:
        """Playlists de la bibliotheque, quel que soit le service. Une panne est signalee."""
        if self.key in STATIONS_ONLY:
            return []
        if self.key == AMAZON:
            return [{"id": p["id"], "titre": p["nom"]} for p in await self.playlists()]
        if self.key == PLEX:
            folders = [i for i in await self._root_items() if i["type"] == "dossier"]
            named = [f for f in folders if "playlist" in f["id"].casefold()]
            found = await self._read_folders(named or folders, LIST_LIMIT if named else ROW_LIMIT)
            return [item for content in found for item in content if item["type"] == "playlist"]
        if self.key == APPLE:
            items = await self._apple_playlists(strict=True)
        else:
            items = await self._resources("containers", "playlists")
        return [item for item in self.clean(items) if item["type"] == "playlist"]

    async def home(self) -> list[dict[str, Any]]:
        """Rangees de la page d'accueil, hors playlists suivies."""
        if self.key in FOLDERS:
            return await self._folders_home()
        if self.key in STATIONS_ONLY:
            page = await self.session.get(f"{self._v2}/containers/root/browse?muse2=true")
            rows = [
                {
                    "titre": section.get("title", ""),
                    "items": [i for i in self.clean(section.get("items")) if i["type"] == "station"],
                }
                for section in (page.get("sections") or {}).get("items") or []
            ]
            return [row for row in rows if row["items"]]
        page, own = await asyncio.gather(
            self.session.get(f"{self._v2}/containers/root/browse?muse2=true"),
            self._own_lists(),
        )
        rows = [
            {"titre": section.get("title", ""), "items": self.clean(section.get("items"))}
            for section in (page.get("sections") or {}).get("items") or []
            if "library%3Aplaylists%3Afollowed" not in section.get("id", "")
        ]
        for row in rows:
            row["items"] = [i for i in row["items"] if i["type"] in ("playlist", "album", "station")]
        rows = [row for row in rows if row["items"]]
        if mine := self.clean(own):
            if self.key == AMAZON:  # apres ses playlists, ajoutees a part
                rows.insert(2, {"titre": "Your albums", "items": mine})
            else:
                rows.insert(0, {"titre": "Your playlists", "items": mine})
        if not self.default and (lists := await self.playlists()):
            # Celles du compte Amazon habituel sont deja en memoire, et donnees avec l'accueil.
            items = [
                {"type": "playlist", "id": p["id"], "titre": p["nom"], "image": p["image"]} for p in lists
            ]
            rows.insert(0, {"titre": "Your playlists", "items": items})
        return rows

    async def _root_items(self) -> list[dict[str, Any]]:
        """Ce que montre l'accueil du service, dossiers compris."""
        page = await self.session.get(f"{self._v2}/containers/root/browse?muse2=true")
        return [
            item
            for section in (page.get("sections") or {}).get("items") or []
            for item in self.clean(section.get("items"), folders=True)
        ]

    async def _folders_home(self) -> list[dict[str, Any]]:
        """Une rangee par dossier de l'accueil, avec ce qu'il contient."""
        if first := FIRST_FOLDER.get(self.key):
            items = self.clean(await self._resources("containers", first), folders=True)
        else:
            items = await self._root_items()
        folders = [item for item in items if item["type"] == "dossier"]
        rows = [{"titre": "Highlights", "items": [item for item in items if item["type"] != "dossier"]}]
        if self.key == PLEX:
            # Une bibliotheque peut etre grande : ses dossiers s'ouvrent aussi en entier.
            rows.append({"titre": KIND_ROWS["dossier"], "items": folders})
        for folder, content in zip(folders, await self._read_folders(folders, ROW_LIMIT), strict=True):
            rows.append({"titre": folder["titre"], "items": content})
        return [row for row in rows if row["items"]]

    async def _read_folders(
        self, folders: list[dict[str, Any]], limit: int = LIST_LIMIT
    ) -> list[list[dict[str, Any]]]:
        """Contenu de plusieurs dossiers. Un dossier en panne est vide, sauf s'ils le sont tous."""
        slots = asyncio.Semaphore(PARALLEL)
        failures: list[SonosError] = []

        async def read(folder: dict[str, Any]) -> list[dict[str, Any]]:
            async with slots:
                try:
                    items = await self._resources("containers", folder["id"], limit)
                    return self.clean(items, folders=True)
                except SonosSessionExpired:
                    raise
                except SonosError as err:
                    failures.append(err)
                    self._failures += 1
                    return []

        found = await asyncio.gather(*(read(folder) for folder in folders))
        if folders and len(failures) == len(folders):
            raise failures[0]
        return found

    def known(self, item: dict[str, Any]) -> dict[str, str]:
        """Nom et pochette du catalogue : l'historique Sonos garde les premiers recus, meme faux ou vides."""
        for found in self._content[1] if self._content else []:
            if (found["type"], found["id"]) == (item["type"], item["id"]):
                return {key: found[key] for key in ("titre", "image") if found[key]}
        return {}

    @property
    def to_prepare(self) -> bool:
        """Les dossiers doivent-ils encore etre lus ?"""
        return self.key in NOT_SEARCHABLE and self._content is None

    async def prepare_search(self) -> None:
        """Lire les dossiers d'avance : la premiere recherche est alors immediate."""
        if self.key in NOT_SEARCHABLE:
            await self._all_content()

    async def _all_content(self) -> list[dict[str, Any]]:
        """Tout ce que contiennent les dossiers, garde quelques heures."""
        async with self._content_lock:  # deux recherches a la fois ne lisent les dossiers qu'une fois
            if not self._content or self._content[0] <= monotonic():
                before = self._failures
                content = await self._read_all_content()
                kept = CONTENT_KEPT if self._failures == before else PARTIAL_KEPT
                self._content = (monotonic() + kept, content)
            return self._content[1]

    async def _read_all_content(self) -> list[dict[str, Any]]:
        found: dict[tuple[str, str], dict[str, Any]] = {}
        level = [item for row in await self._folders_home() for item in row["items"]]
        read = 0
        for depth in range(FOLDER_LEVELS):
            new = {(i["type"], i["id"]): i for i in level if (i["type"], i["id"]) not in found}
            found |= new
            folders = [i for i in new.values() if i["type"] == "dossier"][: FOLDER_LIMIT - read]
            if not folders or depth == FOLDER_LEVELS - 1:
                break
            read += len(folders)
            level = [item for content in await self._read_folders(folders) for item in content]
        return list(found.values())

    async def _search_folders(self, query: str) -> list[dict[str, Any]]:
        """Chercher par le nom, dans les dossiers du service."""
        wanted = _plain(query)
        words = wanted.split()
        found = [i for i in await self._all_content() if all(w in _plain(i["titre"]) for w in words)]
        # Le nom exact d'abord, puis ceux qui commencent pareil.
        found.sort(key=lambda i: (_plain(i["titre"]) != wanted, not _plain(i["titre"]).startswith(wanted)))
        return _by_kind(found, FOUND_LIMIT) if words else []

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
        if self.key in NOT_SEARCHABLE:
            return await self._search_folders(query)
        if self.key != PLEX:
            return await self._search_service(query)
        # La recherche propre a Plex est parfois en panne, alors que celle de l'onglet "Tout" repond.
        try:
            if rows := await self._search_service(query):
                return rows
        except SonosSessionExpired:
            raise
        except SonosError as err:
            LOGGER.debug("Search of this service unavailable: %s", err)
        return await self._search_everywhere(query)

    async def _search_everywhere(self, query: str) -> list[dict[str, Any]]:
        """La recherche generale de Sonos, limitee a ce service."""
        result = await self.session.get(
            f"/api/content/v1/households/{quote(self._household, safe='')}"
            f"/search?query={quote(query, safe='')}&services={self._service}&count=20"
        )
        found = [
            item
            for block in result.get("services") or []
            if str(block.get("accountId")) == self.account
            for item in self.clean(block.get("resources"))
        ]
        return _by_kind(found)

    async def _search_service(self, query: str) -> list[dict[str, Any]]:
        """La recherche propre au service."""
        result = await self.session.get(
            f"/api/content/v1/households/{quote(self._household, safe='')}"
            f"/services/{self._service}/accounts/{self.account}"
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
        rows: dict[str, list[dict[str, Any]]] = {}
        for kind in order:  # les programmes et les radios en direct vont dans la meme rangee
            rows.setdefault(names[kind], []).extend(self.clean((result.get(kind) or {}).get("resources")))
        return [{"titre": title, "items": items} for title, items in rows.items() if items]

    async def browse(self, kind: str, object_id: str) -> dict[str, Any]:
        """Contenu d'une playlist, d'un album, d'un artiste ou d'un dossier."""
        if kind == "dossier":
            items = self.clean(await self._resources("containers", object_id), folders=True)
            return {"titres": [], "rangees": [row | {"grille": True} for row in _by_kind(items)]}
        if kind != "artiste":
            return {"titres": await self.tracks(kind, object_id), "rangees": []}
        page = await self.session.get(f"{self._v2}/artists/{quote(object_id, safe='')}/browse?muse2=true")
        raw = [
            item
            for section in (page.get("sections") or {}).get("items") or []
            for item in section.get("items") or []
        ]
        rows = [{"titre": "Highlights", "items": self.clean(raw)}]
        for item in raw:
            container = unquote(item.get("resource", {}).get("id", {}).get("objectId", ""))
            listed = container.endswith(("/releases", "/related-artists")) or ARTIST_LISTS.match(container)
            if listed or (self.key == PLEX and (item.get("resource") or {}).get("type") == "CONTAINER"):
                try:
                    found = self.clean(await self._resources("containers", container, 50))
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
            items = self.clean((page.get("tracks") or {}).get("items"))
            for item in items:
                item["album"] = item["album"] or page.get("title", "")
        else:
            items = self.clean(await self._resources("playlists", object_id))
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
        total = min(int(page.get("total") or 0), LIST_LIMIT) if raw else after
        if raw and page.get("total") is None:  # total inconnu : seule l'annonce d'une suite compte
            total = LIST_LIMIT if page.get("nextUri") else after
        return [t for t in self.clean(raw) if t["type"] == "titre"], after, total

    async def _resources(
        self, collection: str, object_id: str, limit: int = LIST_LIMIT
    ) -> list[dict[str, Any]]:
        async def read(offset: int) -> tuple[list[dict[str, Any]], int]:
            page = await self.session.get(
                f"{self._v2}/{collection}/{quote(object_id, safe='')}"
                f"/resources?count={self.page}&offset={offset}&muse2=true"
            )
            found = page.get("items") or []
            total = page.get("total")
            if total is None and page.get("nextUri"):  # total inconnu, mais il y a une suite
                total = offset + len(found) + 1
            return found, int(total or 0)

        items, total = await read(0)
        total = min(total, limit)
        if len(items) == self.page and total > self.page + 1:
            # La suite d'un seul coup, quatre pages a la fois.
            offsets = list(range(self.page, total, self.page))
            for index in range(0, len(offsets), PARALLEL):
                pages = await asyncio.gather(*(read(o) for o in offsets[index : index + PARALLEL]))
                items += [item for batch, _ in pages for item in batch]
            return items[:limit]
        while items and len(items) < total:
            batch, known = await read(len(items))
            if not batch:
                break
            items += batch
            total = max(total, min(known, limit))
        return items[:limit]


KINDS = {
    "PLAYLIST": "playlist",
    "ALBUM": "album",
    "ARTIST": "artiste",
    "TRACK": "titre",
    "PROGRAM": "station",
    "STREAM": "station",
}
KIND_ROWS = {
    "station": "Stations",
    "dossier": "Categories",
    "playlist": "Playlists",
    "album": "Albums",
    "artiste": "Artists",
    "titre": "Tracks",
}
# Les episodes de podcast sont aussi des "TRACK", mais se lisent autrement.
# "librarytrack:" : les titres ajoutes a la bibliotheque Apple Music.
TRACKS = re.compile(r".*:track:|song:|librarytrack:|tr(-flac)?:\d")
# Stations dont le format est connu : Sonos Radio, TuneIn, Calm Radio, Deezer, Spotify, iHeartRadio et Rova.
STATIONS = re.compile(
    r"sonos:|s\d+$|stream:\d+$|flow(-|$)|radio-(artist|track)-\d|spotify:(artist|track)Radio:"
    r"|(live_stations|artist_radio)\.\d+$|station:[\w-]+$"
)
# Discographie, playlists et artistes proches d'un artiste Deezer.
ARTIST_LISTS = re.compile(r"(albums|playlists|related)-artist-\d+$")


def _plain(text: str) -> str:
    """Texte sans majuscules ni accents, pour comparer des noms."""
    letters = unicodedata.normalize("NFKD", text.casefold())
    return " ".join("".join(c for c in letters if not unicodedata.combining(c)).split())


def _by_kind(items: list[dict[str, Any]], limit: int | None = None) -> list[dict[str, Any]]:
    """Une rangee par sorte de contenu."""
    rows = [
        {"titre": title, "items": [i for i in items if i["type"] == kind][:limit]}
        for kind, title in KIND_ROWS.items()
    ]
    return [row for row in rows if row["items"]]


def _normalize(
    items: list[dict[str, Any]] | None, folders: bool = False, music_only: bool = False
) -> list[dict[str, Any]]:
    """Ramener les deux formats de Sonos a un seul. Les dossiers sont ignores, sauf demande."""
    result = []
    for item in items or []:
        raw_type = str(item.get("type", "")).removeprefix("ITEM_")
        if raw_type == "STATION":  # programme Sonos ou radio en direct
            raw_type = (item.get("resource") or {}).get("type", "")
        kind = KINDS.get(raw_type)
        if folders and (item.get("resource") or item).get("type") == "CONTAINER":
            kind = "dossier"
        raw_id = item.get("id")
        if not isinstance(raw_id, dict):
            raw_id = (item.get("resource") or {}).get("id") or {}
        object_id = unquote(raw_id.get("objectId", ""))
        if not kind or not object_id or (kind == "titre" and not music_only and not TRACKS.match(object_id)):
            continue
        if kind in ("titre", "playlist") and "ACTION_PLAY" not in (item.get("actions") or ["ACTION_PLAY"]):
            continue
        if kind == "station" and not STATIONS.match(object_id):
            continue
        images = item.get("images") or {}
        image = images.get("tile1x1") if isinstance(images, dict) else (images[0] or {}).get("url")
        extra = _defaults(item.get("defaults") or (item.get("resource") or {}).get("defaults"))
        artists = ", ".join(a["name"] for a in item.get("artists") or [] if a.get("name"))
        summary = item.get("summary")
        if music_only and not artists and isinstance(summary, dict):
            artists = str(summary.get("content") or "")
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
