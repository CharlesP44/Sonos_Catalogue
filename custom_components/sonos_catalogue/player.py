"""Lecture locale : les ordres vont directement aux enceintes."""

from __future__ import annotations

import random
import re
import time
from collections.abc import Callable
from typing import Any, NamedTuple
from urllib.parse import quote, unquote
from xml.sax.saxutils import escape

from .catalogue import AMAZON, APPLE, DEEZER, DEEZER_US, PLEX, SPOTIFY, SPOTIFY_US, YOUSEE
from .const import LOGGER

CHUNK = 16  # maximum accepte par Sonos en un seul ordre
# L'enceinte verifie chaque titre (0,4 s) : de petits lots laissent la place a un nouveau choix.
SMALL_CHUNK = 4
CONTAINER_FLAGS = 8300
CONTAINER_TIMEOUT = 60
# Une playlist entiere part en un seul ordre : l'enceinte lit elle-meme son contenu.
CONTAINERS = {
    "playlist": ("1006206c", "object.container.playlistContainer"),
    "album": ("1004206c", "object.container.album.musicAlbum"),
}
# YouSee : ses playlists partent sans option (releve sur une enceinte ; l'album est deduit).
PLAIN_CONTAINERS = {"playlist": "00060000", "album": "00040000"}
# Plex : l'enceinte trouve elle-meme le format du titre (MP3, FLAC...), que le catalogue ne donne pas toujours.
PLEX_TRACK = ("10036020", "object.item.audioItem.musicTrack")
CHECK_EVERY = 0.4  # secondes entre deux verifications du demarrage
START_LIMIT = 8.0
STATION_FLAGS = 8300
STREAM_FLAGS = 8224
LIVE_FLAGS = 8232  # Calm Radio, iHeartRadio et Rova


class Format(NamedTuple):
    """Forme de l'adresse d'un titre, relevee sur les enceintes."""

    scheme: str
    suffix: str
    flags: int
    mime: str


FORMATS = {
    AMAZON: Format("x-sonosapi-hls-static", "", 40, "application/vnd.apple.mpegurl"),
    APPLE: Format("x-sonos-http", ".mp4", 8232, "audio/aac"),
    SPOTIFY: Format("x-sonos-spotify", "", 8232, "audio/x-spotify"),
    DEEZER: Format("x-sonos-http", ".mp3", 8224, "audio/mpeg"),
    YOUSEE: Format("x-sonos-http", ".mp4", 8232, "audio/mp4"),
}
DEEZER_FLAC = Format("x-sonos-http", ".flac", 8232, "audio/flac")
SAME_FORMAT = {SPOTIFY_US: SPOTIFY, DEEZER_US: DEEZER}


def _format(track_id: str, link: dict[str, str]) -> Format:
    """Deezer melange des titres FLAC et MP3 ; les autres services n'ont qu'une forme."""
    if track_id.startswith("tr-flac:"):
        return DEEZER_FLAC
    return FORMATS[SAME_FORMAT.get(link["key"], link["key"])]


def _object_id(track_id: str) -> str:
    return re.sub(r"%[0-9A-F]{2}", lambda m: m[0].lower(), quote(track_id, safe="").replace("~", "%7E"))


def service_number(link: dict[str, str]) -> int:
    """Numero court du service, tel que les enceintes le connaissent."""
    return (int(link["service"]) - 7) // 256


def parse_uri(uri: str) -> tuple[str, int] | None:
    """Titre joue par l'enceinte : (identifiant dans le catalogue, numero court du service)."""
    found = re.match(
        r"x-sonos[\w-]*:([^?]+?)(?:\.(?:mp4|mp3|flac|mpd|m4a|ogg|wav|aac|wma|aiff?))?\?(?:.*&)?sid=(\d+)", uri
    )
    return (unquote(found[1]), int(found[2])) if found else None


def uri_account(uri: str) -> str:
    """Numero du compte qui joue ce titre."""
    found = re.search(r"[?&]sn=(\d+)", uri)
    return found[1] if found else ""


def _is_tunein(station_id: str) -> bool:
    return re.fullmatch(r"s\d+", station_id) is not None


def _is_stream(station_id: str) -> bool:
    """Radio en direct, et non un programme de titres."""
    return _is_tunein(station_id) or station_id.startswith(("stream:", "live_stations.", "station:"))


def _program_flags(station_id: str) -> int:
    """Les programmes d'iHeartRadio partent sans option."""
    return 0 if station_id.startswith("artist_radio.") else STATION_FLAGS


def station_uri(station_id: str, link: dict[str, str]) -> str:
    """Adresse d'une station ou d'une radio en direct."""
    if _is_stream(station_id):
        scheme = "x-sonosapi-stream"
        flags = STREAM_FLAGS if _is_tunein(station_id) else LIVE_FLAGS
    else:
        scheme, flags = "x-sonosapi-radio", _program_flags(station_id)
    return f"{scheme}:{_object_id(station_id)}?sid={service_number(link)}&flags={flags}&sn={link['account']}"


def station_metadata(station: dict[str, Any], link: dict[str, str]) -> str:
    """Nom de la station et compte a utiliser. Sonos Radio s'en passe."""
    if station["id"].startswith("sonos:"):
        return ""
    prefix = "10092020" if _is_stream(station["id"]) else f"100c{_program_flags(station['id']):04x}"
    image = str(station.get("image") or "")
    art = ""
    if _is_stream(station["id"]) and not _is_tunein(station["id"]) and image.startswith("https://"):
        # Sans elle, l'historique Sonos montre la station sans pochette.
        art = f"<upnp:albumArtURI>{escape(image)}</upnp:albumArtURI>"
    return (
        '<DIDL-Lite xmlns:dc="http://purl.org/dc/elements/1.1/"'
        ' xmlns:upnp="urn:schemas-upnp-org:metadata-1-0/upnp/"'
        ' xmlns:r="urn:schemas-rinconnetworks-com:metadata-1-0/"'
        ' xmlns="urn:schemas-upnp-org:metadata-1-0/DIDL-Lite/">'
        f'<item id="{prefix}{_object_id(station["id"])}" parentID="-1" restricted="true">'
        f"<dc:title>{escape(station.get('titre') or '')}</dc:title>"
        f"<upnp:class>object.item.audioItem.audioBroadcast</upnp:class>{art}"
        '<desc id="cdudn" nameSpace="urn:schemas-rinconnetworks-com:metadata-1-0/">'
        f"SA_RINCON{link['service']}_X_#Svc{link['service']}-0-Token</desc></item></DIDL-Lite>"
    )


def track_uri(track_id: str, link: dict[str, str]) -> str:
    """Adresse que l'enceinte utilise pour un titre."""
    form = _format(track_id, link)
    return (
        f"{form.scheme}:{_object_id(track_id)}{form.suffix}"
        f"?sid={service_number(link)}&flags={form.flags}&sn={link['account']}"
    )


def track_metadata(track: dict[str, Any], link: dict[str, str]) -> str:
    """Titre, artiste, album et pochette, au format attendu par Sonos."""
    form = _format(track["id"], link)
    fields = ""
    for tag, key in (
        ("dc:creator", "artiste"),
        ("upnp:album", "album"),
        ("upnp:albumArtURI", "image"),
    ):
        if track.get(key):
            fields += f"<{tag}>{escape(track[key])}</{tag}>"
    seconds = int(track.get("duree") or 0)
    duration = f' duration="{seconds // 3600}:{seconds // 60 % 60:02}:{seconds % 60:02}"' if seconds else ""
    return (
        '<DIDL-Lite xmlns:dc="http://purl.org/dc/elements/1.1/"'
        ' xmlns:upnp="urn:schemas-upnp-org:metadata-1-0/upnp/"'
        ' xmlns:r="urn:schemas-rinconnetworks-com:metadata-1-0/"'
        ' xmlns="urn:schemas-upnp-org:metadata-1-0/DIDL-Lite/">'
        f'<item id="1003{form.flags:04x}{_object_id(track["id"])}" parentID="-1" restricted="true">'
        f"<dc:title>{escape(track.get('titre') or '')}</dc:title>"
        "<upnp:class>object.item.audioItem.musicTrack</upnp:class>"
        f"{fields}"
        f'<res protocolInfo="sonos.com-http:*:{form.mime}:*"{duration}>'
        f"{escape(track_uri(track['id'], link))}</res>"
        '<desc id="cdudn" nameSpace="urn:schemas-rinconnetworks-com:metadata-1-0/">'
        f"SA_RINCON{link['service']}_{escape(link['username'])}</desc>"
        "</item></DIDL-Lite>"
    )


def group_speakers(speakers: list[Any]) -> Any:
    """Former exactement le groupe demande et renvoyer son enceinte principale."""
    wanted = {s.uid for s in speakers}

    def members(speaker: Any) -> set[str]:
        return {m.uid for m in speaker.group.members if m.is_visible}

    if members(speakers[0]) == wanted:
        return speakers[0].group.coordinator
    # Garder de preference une enceinte deja principale : les pieces non choisies
    # ne sont pas interrompues.
    leader = next((s for s in speakers if s.is_coordinator and members(s) <= wanted), None)
    if leader is None:
        leader = speakers[0]
        leader.unjoin()
        for _ in range(15):
            if leader.is_coordinator:
                break
            time.sleep(0.2)
            leader.zone_group_state.clear_cache()
    inside = members(leader)
    for speaker in speakers:
        if speaker.uid not in inside:
            speaker.join(leader)
    return leader


def connect(ips: list[str]) -> list[Any]:
    """Enceintes a commander."""
    from soco import SoCo  # noqa: PLC0415 - fourni par l'integration Sonos

    return [SoCo(ip) for ip in ips]


def prepare(ips: list[str]) -> Any:
    """Grouper les enceintes choisies (appel bloquant)."""
    return group_speakers(connect(ips))


def play_station(ips: list[str], station: dict[str, Any], link: dict[str, str]) -> Any:
    """Grouper les enceintes et lancer une station (appel bloquant)."""
    leader = prepare(ips)
    leader.play_uri(station_uri(station["id"], link), station_metadata(station, link))
    return leader


def wait_playing(leader: Any, stale: Callable[[], bool]) -> bool:
    """Verifier que la musique demarre ; relancer une fois si l'enceinte est restee a l'arret."""
    for attempt in range(2):
        stopped = 0
        limit = time.monotonic() + START_LIMIT
        while time.monotonic() < limit:
            if stale():
                return True
            state = leader.get_current_transport_info()["current_transport_state"]
            if state == "PLAYING":
                return True
            stopped = 0 if state == "TRANSITIONING" else stopped + 1
            if stopped > 3:
                break
            time.sleep(CHECK_EVERY)
        if not attempt:
            leader.play()
    return False


def play_queue(leader: Any, start: int, shuffle: bool) -> None:
    """Passer sur la file, puis la lancer. Une radio ou la TV refusent le mode aleatoire."""
    leader.avTransport.SetAVTransportURI(
        [
            ("InstanceID", 0),
            ("CurrentURI", f"x-rincon-queue:{leader.uid}#0"),
            ("CurrentURIMetaData", ""),
        ]
    )
    leader.shuffle = shuffle
    leader.play_from_queue(start)


def add_container(
    leader: Any, element: dict[str, Any], link: dict[str, str], position: int, as_next: bool = False
) -> int:
    """Ajouter une playlist ou un album entier, ou un titre Plex. Renvoie 0 si l'enceinte n'en veut pas."""
    from soco.exceptions import SoCoUPnPException  # noqa: PLC0415

    if element["type"] == "titre" and link["key"] == PLEX:
        prefix, kind = PLEX_TRACK
    elif element["type"] in CONTAINERS:
        prefix, kind = CONTAINERS[element["type"]]
    else:
        return 0
    flags = CONTAINER_FLAGS
    if link["key"] == YOUSEE:
        prefix, flags = PLAIN_CONTAINERS[element["type"]], 0
    item = prefix + _object_id(element["id"])
    uri = f"x-rincon-cpcontainer:{item}?sid={service_number(link)}&flags={flags}&sn={link['account']}"
    names = [f"X_#Svc{link['service']}-0-Token"]
    if link.get("several") and link["username"]:
        # Le nom general ne dit pas quel compte doit ouvrir la playlist : donner le vrai d'abord.
        names.insert(0, escape(link["username"]))
    for name in names:
        metadata = (
            '<DIDL-Lite xmlns:dc="http://purl.org/dc/elements/1.1/"'
            ' xmlns:upnp="urn:schemas-upnp-org:metadata-1-0/upnp/"'
            ' xmlns:r="urn:schemas-rinconnetworks-com:metadata-1-0/"'
            ' xmlns="urn:schemas-upnp-org:metadata-1-0/DIDL-Lite/">'
            f'<item id="{item}" parentID="-1" restricted="true">'
            f"<dc:title>{escape(element.get('titre') or '')}</dc:title><upnp:class>{kind}</upnp:class>"
            '<desc id="cdudn" nameSpace="urn:schemas-rinconnetworks-com:metadata-1-0/">'
            f"SA_RINCON{link['service']}_{name}</desc></item></DIDL-Lite>"
        )
        try:
            answer = leader.avTransport.AddURIToQueue(
                [
                    ("InstanceID", 0),
                    ("EnqueuedURI", uri),
                    ("EnqueuedURIMetaData", metadata),
                    ("DesiredFirstTrackNumberEnqueued", position),
                    ("EnqueueAsNext", int(as_next)),
                ],
                timeout=CONTAINER_TIMEOUT,
            )
        except SoCoUPnPException as err:
            LOGGER.debug("Container refused by the speaker (%s)", err.error_code)
            continue
        if count := int(answer.get("NumTracksAdded") or 0):
            return count
    return 0


def find_track(leader: Any, track_id: str) -> int | None:
    """Position d'un titre dans la file (a partir de 0)."""
    name = re.escape(_object_id(track_id))
    if deezer := re.fullmatch(r"tr(?:-flac)?:(\d+)", track_id):  # la qualite peut differer
        name = rf"tr(?:-\w+)?%3a{deezer[1]}"
    elif plex := re.fullmatch(r"(\w+):\d*:(\d+):track", track_id):  # le numero de bibliotheque peut manquer
        name = rf"{plex[1]}%3a\d*%3a{plex[2]}%3atrack"
    wanted = re.compile(rf":{name}(?=[.?]|$)", re.IGNORECASE)
    start = 0
    while True:
        batch = leader.get_queue(start, 200)
        for index, item in enumerate(batch):
            if item.resources and wanted.search(item.resources[0].uri):
                return start + index
        start += len(batch)
        if not len(batch) or start >= batch.total_matches:
            return None


def start_container(
    leader: Any, element: dict[str, Any], link: dict[str, str], shuffle: bool, start_id: str | None
) -> int:
    """Remplacer la file par une playlist entiere. 0 : il faut passer titre par titre."""
    leader.clear_queue()
    count = add_container(leader, element, link, 1)
    if not count:
        return 0
    start: int | None = random.randrange(count) if shuffle else 0
    if start_id:
        start = find_track(leader, start_id)
        if start is None:
            return 0
    play_queue(leader, start, shuffle)
    return count


def start_list(
    coordinator: Any,
    tracks: list[dict[str, Any]],
    link: dict[str, str],
    start: int,
    stale: Callable[[], bool],
) -> int:
    """Remplacer la file et lancer la lecture. Renvoie la taille de la file."""
    coordinator.clear_queue()
    started = False
    for index in range(0, len(tracks), SMALL_CHUNK):
        if started and stale():
            break
        chunk = tracks[index : index + SMALL_CHUNK]
        _enqueue(coordinator, chunk, link, index + 1)
        if not started and start < index + len(chunk):
            play_queue(coordinator, start, False)  # le melange est deja fait dans la liste
            started = True
    return coordinator.queue_size


def append(
    coordinator: Any,
    tracks: list[dict[str, Any]],
    link: dict[str, str],
    expected: int,
    stale: Callable[[], bool],
) -> int | None:
    """Completer la file. Renvoie None si quelqu'un l'a changee, ou a choisi autre chose."""
    for index in range(0, len(tracks), SMALL_CHUNK):
        if stale() or not coordinator.is_coordinator or coordinator.queue_size != expected:
            return None
        _enqueue(coordinator, tracks[index : index + SMALL_CHUNK], link, expected + 1)
        expected = coordinator.queue_size
    return expected


def insert(
    ips: list[str], element: dict[str, Any], tracks: list[dict[str, Any]], link: dict[str, str], mode: str
) -> tuple[Any, int]:
    """Ajouter a la file en cours ; le mode "lire" joue aussitot (appel bloquant).

    Sans titres, l'element entier est ajoute. Renvoie l'enceinte et le nombre d'ajouts.
    """
    speakers = connect(ips)
    coordinator = group_speakers(speakers) if mode == "lire" else speakers[0].group.coordinator
    media = coordinator.avTransport.GetMediaInfo([("InstanceID", 0)])
    on_queue = (media.get("CurrentURI") or "").startswith("x-rincon-queue:")
    size = coordinator.queue_size
    position = size + 1
    if on_queue and size and mode != "ajouter":
        current = int(coordinator.get_current_track_info().get("playlist_position") or 0)
        position = min(current, size) + 1
    if not tracks:
        count = add_container(coordinator, element, link, position, mode == "ensuite")
        if count and not size:
            coordinator.play_from_queue(0)
        return coordinator, count
    for index in range(0, len(tracks), CHUNK):
        _enqueue(coordinator, tracks[index : index + CHUNK], link, position + index, mode != "ajouter")
        if index == 0 and (mode == "lire" or size == 0):
            coordinator.play_from_queue(position - 1)
    return coordinator, len(tracks)


def _enqueue(
    coordinator: Any,
    tracks: list[dict[str, Any]],
    link: dict[str, str],
    position: int,
    as_next: bool = False,
) -> None:
    from soco.exceptions import SoCoUPnPException  # noqa: PLC0415

    if link["key"] == PLEX:
        before = position
        for track in tracks:
            position += add_container(coordinator, {**track, "type": "titre"}, link, position, as_next)
        if position == before:
            raise ValueError("no track accepted by the speaker")
        return
    uris = [track_uri(t["id"], link) for t in tracks]
    metadata = [track_metadata(t, link) for t in tracks]
    try:
        coordinator.avTransport.AddMultipleURIsToQueue(
            [
                ("InstanceID", 0),
                ("UpdateID", 0),
                ("NumberOfURIs", len(tracks)),
                ("EnqueuedURIs", " ".join(uris)),
                ("EnqueuedURIsMetaData", " ".join(metadata)),
                ("ContainerURI", ""),
                ("ContainerMetaData", ""),
                ("DesiredFirstTrackNumberEnqueued", position),
                ("EnqueueAsNext", int(as_next)),
            ]
        )
    except SoCoUPnPException:
        # Un titre refuse fait echouer le lot : les ajouter un par un.
        refused = 0
        for uri, meta in zip(uris, metadata, strict=True):
            try:
                coordinator.avTransport.AddURIToQueue(
                    [
                        ("InstanceID", 0),
                        ("EnqueuedURI", uri),
                        ("EnqueuedURIMetaData", meta),
                        ("DesiredFirstTrackNumberEnqueued", position),
                        ("EnqueueAsNext", int(as_next)),
                    ]
                )
                position += 1
            except SoCoUPnPException:
                refused += 1
        if refused == len(tracks):
            raise


def read_queue(ip: str, start: int, count: int) -> dict[str, Any]:
    """Une partie de la file d'attente, avec les pochettes (appel bloquant)."""
    leader = connect([ip])[0].group.coordinator
    source = str(leader.avTransport.GetMediaInfo([("InstanceID", 0)]).get("CurrentURI") or "")
    if source.startswith("x-rincon-queue:") and "#" in source and not source.endswith("#0"):
        # Alexa et d'autres applications ont leur propre file : la notre est restee telle quelle derriere.
        return {"total": 0, "titres": [], "ailleurs": True}
    queue = leader.get_queue(start, count)
    tracks = []
    for item in queue:
        image = getattr(item, "album_art_uri", None) or ""
        tracks.append(
            {
                "titre": getattr(item, "title", None) or "",
                "artiste": getattr(item, "creator", None) or "",
                "album": getattr(item, "album", None) or "",
                "image": image,
            }
        )
    return {"total": queue.total_matches, "titres": tracks}


# Son venu d'ailleurs (TV, entree audio, AirPlay...) : l'enceinte ne gere pas les titres.
EXTERNAL = ("x-sonos-htastream:", "x-rincon-stream:", "x-sonos-vli:")


def crossfade(ip: str, wanted: bool | None = None) -> bool | None:
    """Fondu enchaine du groupe : le lire, ou le regler (appel bloquant). None s'il est impossible."""
    from soco.exceptions import SoCoUPnPException  # noqa: PLC0415

    leader = connect([ip])[0].group.coordinator
    if wanted is None:
        media = leader.avTransport.GetMediaInfo([("InstanceID", 0)])
        if str(media.get("CurrentURI") or "").startswith(EXTERNAL):
            return None
        return bool(leader.cross_fade)
    try:
        leader.cross_fade = wanted
    except SoCoUPnPException as err:
        if str(err.error_code) == "712":  # refuse, par exemple, quand Alexa a lance la musique
            return None
        raise
    return bool(leader.cross_fade)


def can_seek(ip: str) -> bool:
    """L'enceinte accepte-t-elle d'avancer dans le titre en cours (appel bloquant) ?"""
    return "SeekTime" in connect([ip])[0].group.coordinator.available_actions


def move_track(ip: str, source: int, target: int, title: str) -> bool:
    """Deplacer un titre (positions a partir de 0). False si la file a change."""
    coordinator = connect([ip])[0].group.coordinator
    found = coordinator.get_queue(source, 1)
    if not found or (getattr(found[0], "title", None) or "") != title:
        return False
    if target >= found.total_matches:
        return False
    if source != target:
        coordinator.avTransport.ReorderTracksInQueue(
            [
                ("InstanceID", 0),
                ("StartingIndex", source + 1),
                ("NumberOfTracks", 1),
                # Sonos insere avant cette position, comptee dans la file d'origine.
                ("InsertBefore", target + 2 if target > source else target + 1),
                ("UpdateID", 0),
            ]
        )
    return True


def save_queue(ip: str, name: str) -> None:
    """Enregistrer la file comme playlist Sonos (appel bloquant)."""
    connect([ip])[0].group.coordinator.create_sonos_playlist_from_queue(name)


def sonos_playlists(ip: str) -> list[dict[str, str]]:
    """Playlists enregistrees dans Sonos (appel bloquant)."""
    found = connect([ip])[0].get_sonos_playlists(complete_result=True)
    return [{"id": p.item_id, "titre": p.title} for p in found]


def play_sonos_playlist(ips: list[str], playlist_id: str, shuffle: bool) -> tuple[Any, int | None]:
    """Lancer une playlist Sonos : enceinte et nombre de titres, None si elle n'existe plus (appel bloquant)."""
    speaker = connect(ips)[0]
    playlist = next(
        (p for p in speaker.get_sonos_playlists(complete_result=True) if p.item_id == playlist_id),
        None,
    )
    if playlist is None:
        return speaker, None
    leader = prepare(ips)
    leader.clear_queue()
    leader.add_to_queue(playlist)
    size = leader.queue_size
    if size:
        play_queue(leader, random.randrange(size) if shuffle else 0, shuffle)
    return leader, size
