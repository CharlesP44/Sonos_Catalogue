"""Plex : la musique de son propre serveur, rangee en dossiers."""

from types import SimpleNamespace

import pytest

from custom_components.sonos_catalogue import player
from custom_components.sonos_catalogue.catalogue import PLEX
from custom_components.sonos_catalogue.session import SonosError

from .test_formats import catalogue, entry, link

LINK = link(PLEX, 54279, 9)
SERVER = "ab12"
TRACK = f"{SERVER}:3:3973:track"


class Speaker:
    """Une enceinte qui retient ce qu'on lui demande d'ajouter."""

    def __init__(self, refused=False):
        self.asked = []
        self.refused = refused
        self.avTransport = self

    def AddURIToQueue(self, args, **_):  # noqa: N802 - nom impose par Sonos
        self.asked.append(dict(args))
        return {"NumTracksAdded": "0" if self.refused else "1"}


def library():
    return {
        "/root/browse": {
            "sections": {
                "items": [
                    {
                        "items": [
                            entry("ITEM_AUDIO", "CONTAINER", "ab12:3:albums:directory", "Albums"),
                            entry("ITEM_AUDIO", "CONTAINER", "ab12:3:playlists:directory", "Playlists"),
                            entry("ITEM_STATION", "PROGRAM", "ab12:3:radio:station", "Library radio"),
                        ]
                    }
                ]
            }
        },
        "/containers/ab12%3A3%3Aalbums": {"items": [entry("ITEM_ALBUM", "ALBUM", "ab12:3:7:album", "One")]},
        "/containers/ab12%3A3%3Aplaylists": {
            "items": [entry("ITEM_PLAYLIST", "PLAYLIST", "ab12::8:playlist", "Mine")]
        },
    }


async def test_home_shows_folders_and_their_content():
    rows = await catalogue(PLEX, library()).home()
    assert [(r["titre"], [i["titre"] for i in r["items"]]) for r in rows] == [
        ("Categories", ["Albums", "Playlists"]),
        ("Albums", ["One"]),
        ("Playlists", ["Mine"]),
    ]


async def test_own_playlists():
    assert [p["id"] for p in await catalogue(PLEX, library()).own_playlists()] == ["ab12::8:playlist"]


@pytest.mark.parametrize("answer", [{}, SonosError("ERROR_SERVICE_NOT_AVAILABLE")])
async def test_general_search_when_the_one_of_plex_fails(answer):
    track = {
        "type": "TRACK",
        "name": "Song",
        "id": {"objectId": "ab12%3A%3A3973%3Atrack"},
        "summary": {"content": "Someone"},
    }
    found = catalogue(PLEX, {})

    async def get(path):
        if "/accounts/" not in path:
            return {
                "services": [
                    {"accountId": "7", "resources": [track]},
                    {"accountId": "8", "resources": [{**track, "name": "Other account"}]},
                ]
            }
        if isinstance(answer, Exception):
            raise answer
        return answer

    found.session = SimpleNamespace(get=get)
    (row,) = await found.search("song")
    assert row["titre"] == "Tracks"
    assert [(i["titre"], i["artiste"], i["id"]) for i in row["items"]] == [
        ("Song", "Someone", "ab12::3973:track")
    ]


async def test_artist_opens_its_albums():
    pages = {
        "/artists/": {
            "sections": {"items": [{"items": [entry("ITEM_AUDIO", "CONTAINER", "ab12:3:x", "All")]}]}
        },
        "/containers/ab12%3A3%3Ax/": {"items": [entry("ITEM_ALBUM", "ALBUM", "ab12:3:7:album", "One")]},
    }
    artist = await catalogue(PLEX, pages).browse("artiste", "ab12:3:5:artist")
    assert [(r["titre"], r["items"][0]["titre"]) for r in artist["rangees"]] == [("All", "One")]


def test_the_speaker_finds_the_format_of_each_track():
    speaker = Speaker()
    player._enqueue(speaker, [{"id": TRACK, "titre": "A & B"}, {"id": f"{SERVER}::4:track"}], LINK, 5)
    first, second = speaker.asked
    assert first["EnqueuedURI"] == (
        "x-rincon-cpcontainer:10036020ab12%3a3%3a3973%3atrack?sid=212&flags=8300&sn=9"
    )
    assert "A &amp; B" in first["EnqueuedURIMetaData"]
    assert "object.item.audioItem.musicTrack" in first["EnqueuedURIMetaData"]
    assert [a["DesiredFirstTrackNumberEnqueued"] for a in (first, second)] == [5, 6]


def test_refused_tracks_are_reported():
    with pytest.raises(ValueError, match="no track"):
        player._enqueue(Speaker(refused=True), [{"id": TRACK}], LINK, 1)


def test_current_track():
    uri = "x-sonos-http:ab12%3a3%3a3973%3atrack.flac?sid=212&flags=24616&sn=9"
    assert player.parse_uri(uri) == (TRACK, 212)
    item = SimpleNamespace(resources=[SimpleNamespace(uri=uri)])

    class Queue(list):
        total_matches = 1

    leader = SimpleNamespace(get_queue=lambda *_: Queue([item]))
    assert player.find_track(leader, TRACK) == 0
    assert player.find_track(leader, f"{SERVER}::3973:track") == 0
    assert player.find_track(leader, f"{SERVER}:3:397:track") is None
