"""Formats propres a chaque service, releves sur play.sonos.com et sur les enceintes."""

import json

import pytest

from custom_components.sonos_catalogue import player
from custom_components.sonos_catalogue.catalogue import (
    AMAZON,
    APPLE,
    CALM,
    DEEZER,
    IHEART,
    RADIO,
    ROVA,
    SPOTIFY,
    TUNEIN,
    Catalogue,
    _normalize,
)
from custom_components.sonos_catalogue.const import CONF_SERVICES


def link(key, service, account):
    return {"key": key, "service": str(service), "account": str(account), "username": "u"}


SPOTIFY_LINK = link(SPOTIFY, 2311, 6)
DEEZER_LINK = link(DEEZER, 519, 7)
TUNEIN_LINK = link(TUNEIN, 85255, 8)
CALM_LINK = link(CALM, 36871, 10)
IHEART_LINK = link(IHEART, 1543, 4)
ROVA_LINK = link(ROVA, 77319, 5)


@pytest.mark.parametrize(
    ("track", "account", "uri"),
    [
        ("spotify:track:0DiW", SPOTIFY_LINK, "x-sonos-spotify:spotify%3atrack%3a0DiW?sid=9&flags=8232&sn=6"),
        ("tr-flac:3135553", DEEZER_LINK, "x-sonos-http:tr-flac%3a3135553.flac?sid=2&flags=8232&sn=7"),
        (
            "librarytrack:a.1",
            link(APPLE, 52231, 5),
            "x-sonos-http:librarytrack%3aa.1.mp4?sid=204&flags=8232&sn=5",
        ),
        ("tr:3135553", DEEZER_LINK, "x-sonos-http:tr%3a3135553.mp3?sid=2&flags=8224&sn=7"),
    ],
)
def test_track_uri(track, account, uri):
    assert player.track_uri(track, account) == uri
    assert uri.replace("&", "&amp;") in player.track_metadata({"id": track}, account)


@pytest.mark.parametrize(
    ("station", "account", "uri"),
    [
        ("s6566", TUNEIN_LINK, "x-sonosapi-stream:s6566?sid=333&flags=8224&sn=8"),
        ("stream:19", CALM_LINK, "x-sonosapi-stream:stream%3a19?sid=144&flags=8232&sn=10"),
        ("live_stations.6198", IHEART_LINK, "x-sonosapi-stream:live_stations.6198?sid=6&flags=8232&sn=4"),
        ("artist_radio.33221", IHEART_LINK, "x-sonosapi-radio:artist_radio.33221?sid=6&flags=0&sn=4"),
        ("station:theedge", ROVA_LINK, "x-sonosapi-stream:station%3atheedge?sid=302&flags=8232&sn=5"),
        ("flow", DEEZER_LINK, "x-sonosapi-radio:flow?sid=2&flags=8300&sn=7"),
        ("sonos:1", link(RADIO, 77575, 1), "x-sonosapi-radio:sonos%3a1?sid=303&flags=8300&sn=1"),
    ],
)
def test_station_uri(station, account, uri):
    assert player.station_uri(station, account) == uri


def test_station_metadata():
    assert player.station_metadata({"id": "sonos:1", "titre": "A"}, link(RADIO, 77575, 1)) == ""
    text = player.station_metadata({"id": "s1", "titre": "A & B"}, TUNEIN_LINK)
    assert "A &amp; B" in text
    assert "SA_RINCON85255_X_#Svc85255-0-Token" in text
    text = player.station_metadata(
        {"id": "stream:19", "titre": "SLEEP", "image": "https://a/b?c&d"}, CALM_LINK
    )
    assert 'id="10092020stream%3a19"' in text
    assert 'id="100c0000artist_radio.1"' in player.station_metadata({"id": "artist_radio.1"}, IHEART_LINK)
    assert "<upnp:albumArtURI>https://a/b?c&amp;d</upnp:albumArtURI>" in text


@pytest.mark.parametrize(
    ("kind", "object_id", "kept"),
    [
        ("TRACK", "spotify%3Atrack%3A0DiW", True),
        ("TRACK", "tr-flac%3A3135553", True),
        ("TRACK", "spotify%3Aepisode%3A1", False),
        ("STREAM", "s6566", True),
        ("PROGRAM", "flow-multiflow-happy", True),
        ("PROGRAM", "radio-artist-27", True),
        ("PROGRAM", "spotify%3AartistRadio%3A4tZ", True),
        ("TRACK", "librarytrack%3Ai.Ab1", True),
        ("STREAM", "live_stations.6198", True),
        ("PROGRAM", "artist_radio.33221", True),
        ("PROGRAM", "my_radio.favorites-1_x", False),
        ("STREAM", "station%3A2-1-auckland", True),
        ("STREAM", "tunein%3A4371", False),
        ("STREAM", "hls%3Ara.1", False),
        ("PROGRAM", "radio%3Ara.1", False),
        ("PROGRAM", "catalog%3Astation%3Akey%3AA1", False),
    ],
)
def test_only_playable_items_are_kept(kind, object_id, kept):
    item = {"type": f"ITEM_{kind}", "title": "X", "resource": {"type": kind, "id": {"objectId": object_id}}}
    if kind in ("STREAM", "PROGRAM"):
        item["type"] = "ITEM_STATION"
    assert bool(_normalize([item])) is kept


async def test_rova_opens_on_its_stations():
    """Les podcasts de l'accueil sont laisses de cote, et la recherche se fait dans les dossiers."""
    pages = {
        "/root/browse": {
            "sections": {"items": [{"items": [entry("ITEM_AUDIO", "CONTAINER", "root:podcasts", "P")]}]}
        },
        "/containers/root%3Aradio/": {"items": [entry("ITEM_AUDIO", "CONTAINER", "root:radio:nz", "All")]},
        "/containers/root%3Aradio%3Anz/": {
            "items": [entry("ITEM_STATION", "STREAM", "station%3Atheedge", "The Edge")]
        },
    }
    rova = catalogue(ROVA, pages)
    assert [(r["titre"], [i["id"] for i in r["items"]]) for r in await rova.home()] == [
        ("All", ["station:theedge"])
    ]
    assert [r["items"][0]["titre"] for r in await rova.search("edge")] == ["The Edge"]


async def test_iheart_search_in_one_row():
    found = {
        "resourceOrder": ["PROGRAMS", "STREAMS", "PODCASTS"],
        "PROGRAMS": {"resources": [{"type": "PROGRAM", "name": "A", "id": {"objectId": "artist_radio.1"}}]},
        "STREAMS": {"resources": [{"type": "STREAM", "name": "B", "id": {"objectId": "live_stations.2"}}]},
        "PODCASTS": {"resources": [{"type": "PODCAST", "name": "C", "id": {"objectId": "podcast_show.3"}}]},
    }
    rows = await catalogue(IHEART, {"/search": found}).search("x")
    assert [(r["titre"], [i["titre"] for i in r["items"]]) for r in rows] == [("Stations", ["A", "B"])]


class Site:
    """Reponses reduites de play.sonos.com."""

    def __init__(self, pages):
        self.pages = pages

    async def get(self, path):
        return next((page for part, page in self.pages.items() if part in path), {})


def catalogue(key, pages):
    return Catalogue(Site(pages), "h", {"integration-id": key, "service-id": 519, "account-id": 7})


def entry(kind, resource, object_id, title):
    return {"type": kind, "title": title, "resource": {"type": resource, "id": {"objectId": object_id}}}


async def test_deezer_home_and_artist():
    flow = entry("ITEM_STATION", "PROGRAM", "flow", "Flow")
    mine = entry("ITEM_PLAYLIST", "PLAYLIST", "playlist_spotify%3Aplaylist-1", "Mine")
    albums = entry("ITEM_AUDIO", "CONTAINER", "albums-artist-27", "Albums")
    album = entry("ITEM_ALBUM", "ALBUM", "album-1", "Discovery")
    found = catalogue(
        DEEZER,
        {
            "/root/browse": {"sections": {"items": [{"title": "Flow", "items": [flow]}]}},
            "/containers/playlists/": {"total": 1, "items": [mine]},
            "/artists/": {"sections": {"items": [{"items": [albums]}]}},
            "/containers/albums-artist-27/": {"total": 1, "items": [album]},
        },
    )
    home = await found.home()
    assert [(row["titre"], row["items"][0]["id"]) for row in home] == [
        ("Your playlists", "playlist_spotify:playlist-1"),
        ("Flow", "flow"),
    ]
    artist = await found.browse("artiste", "artist-27")
    assert [(row["titre"], row["items"][0]["titre"]) for row in artist["rangees"]] == [
        ("Albums", "Discovery")
    ]


async def test_tunein_search():
    stream = {"type": "STREAM", "name": "RTL2", "id": {"objectId": "s50486"}, "images": [{"url": "u"}]}
    found = catalogue(TUNEIN, {"/search": {"resourceOrder": ["STREAMS"], "STREAMS": {"resources": [stream]}}})
    rows = await found.search("rtl2")
    assert json.dumps(rows).count("s50486") == 1
    assert rows[0]["items"][0]["type"] == "station"


async def test_new_services_appear_despite_old_options(hass, sonos, ready):
    """Un choix fait avant la 1.2.0 ne cache pas les services ajoutes depuis."""
    data = ready.runtime_data
    data.linked = dict.fromkeys((AMAZON, APPLE, SPOTIFY))
    hass.config_entries.async_update_entry(ready, options={CONF_SERVICES: [AMAZON]})
    assert list(data.services) == [AMAZON, SPOTIFY]
