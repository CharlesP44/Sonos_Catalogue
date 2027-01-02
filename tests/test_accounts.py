"""Plusieurs comptes d'un meme service."""

import json
from types import SimpleNamespace

import pytest
from soco.exceptions import SoCoUPnPException

from custom_components.sonos_catalogue import player
from custom_components.sonos_catalogue.catalogue import AMAZON, APPLE, RADIO
from custom_components.sonos_catalogue.const import CONF_SERVICES, DOMAIN

from .test_account import resource
from .test_services import add_speaker, ask

SECOND = {"integration-id": APPLE, "account-id": "12", "username": "secret-user"}


@pytest.fixture
async def two(hass, sonos, ready):
    """Apple Music lie deux fois ; le compte 1 est le dernier de la liste, donc l'habituel."""
    sonos.services = [AMAZON, RADIO, APPLE]
    sonos.others = [SECOND]
    await ready.runtime_data.async_refresh()
    return ready.runtime_data


async def test_each_account_is_kept(hass, two, hass_ws_client):
    assert list(two.services) == [AMAZON, f"{APPLE}@1", f"{APPLE}@12", RADIO]
    answer = (await ask(hass, hass_ws_client, "accueil"))["result"]["services"]
    assert [s["id"] for s in answer] == [AMAZON, APPLE, RADIO]
    assert [s["comptes"] for s in answer] == [
        [],
        [
            {"id": f"{APPLE}@1", "nom": "", "defaut": True},
            {"id": f"{APPLE}@12", "nom": "", "defaut": False},
        ],
        [],
    ]
    assert "secret-user" not in json.dumps(answer)


async def test_name_alone_or_lost_account(sonos, two):
    """Une automatisation ou une epingle d'avant garde le meme compte."""
    assert two.find(APPLE).account == "1"
    assert two.find(f"{APPLE}@12").account == "12"
    assert two.find(f"{APPLE}@77").account == "1"
    sonos.others = []
    await two.async_refresh()
    assert list(two.services) == [AMAZON, APPLE, RADIO]
    assert two.find(f"{APPLE}@12").account == "1"
    sonos.services.remove(APPLE)
    await two.async_refresh()
    assert two.find(f"{APPLE}@12") is None


@pytest.mark.parametrize(
    ("names", "shown"),
    [
        (("Papa", "Maman"), ["Maman", "Papa"]),
        (("Musique", "musique"), ["", ""]),
        (("moi@example.com", "Maman"), ["Maman", ""]),
    ],
)
async def test_labels(hass, sonos, two, hass_ws_client, names, shown):
    """Ni adresse e-mail, ni deux fois le meme nom."""
    sonos.services.remove(APPLE)
    sonos.services.append(APPLE)
    before = sonos.get

    async def get(path):
        found = await before(path)
        if path.endswith("/registrations"):
            apple = [r for r in found if r["integration-id"] == APPLE]
            for registration, name in zip(apple, names, strict=True):
                registration["nickname"] = name
        return found

    sonos.get = get
    await two.async_refresh()
    answer = (await ask(hass, hass_ws_client, "accueil"))["result"]["services"]
    assert [c["nom"] for c in answer[1]["comptes"]] == shown


async def test_pages_are_not_mixed(hass, sonos, two, hass_ws_client):
    """Chaque compte a sa propre page, meme gardee en memoire."""
    before = sonos.get

    async def get(path):
        if "/accounts/" in path and "/browse" in path and "/containers/root/" in path:
            account = path.split("/accounts/")[1].split("/")[0]
            item = resource(f"p{account}", service="1002", name=f"Compte {account}")
            return {"sections": {"items": [{"title": "Top", "items": [item]}]}}
        return await before(path)

    sonos.get = get
    for _ in range(2):
        for account in ("1", "12"):
            rows = (await ask(hass, hass_ws_client, "decouvrir", service=f"{APPLE}@{account}"))["result"]
            names = [i["id"] for r in rows["rangees"] if r["titre"] == "Top" for i in r["items"]]
            assert names == [f"p{account}"]


async def test_second_amazon_account_shows_its_playlists(hass, sonos, two, hass_ws_client):
    sonos.others = [{"integration-id": AMAZON, "account-id": "5"}]
    await two.async_refresh()
    rows = (await ask(hass, hass_ws_client, "decouvrir", service=f"{AMAZON}@5"))["result"]["rangees"]
    assert rows[0]["titre"] == "Your playlists"
    assert rows[0]["items"][0]["titre"] == "Matin"
    rows = (await ask(hass, hass_ws_client, "decouvrir", service=f"{AMAZON}@1"))["result"]["rangees"]
    assert "Your playlists" not in [r["titre"] for r in rows]


async def test_play_uses_the_account(hass, two, hass_ws_client, monkeypatch):
    speaker = add_speaker(hass, hass.config_entries.async_entries(DOMAIN)[0])
    used = []

    async def play(self, coordinator, catalogue, *rest):
        used.append(catalogue.link["account"])
        return 1

    monkeypatch.setattr("custom_components.sonos_catalogue.actions.Launcher.play", play)
    element = {"type": "album", "id": "a1", "titre": "A", "artiste": "", "album": "", "image": "", "duree": 0}
    for service in (APPLE, f"{APPLE}@12"):
        answer = await ask(
            hass,
            hass_ws_client,
            "lire",
            service=service,
            enceintes=[speaker],
            mode="lire",
            aleatoire=False,
            element=element,
        )
        assert answer["success"], answer
    assert used == ["1", "12"]


@pytest.mark.parametrize(("several", "refused"), [(True, False), (True, True), (False, False)])
def test_playlist_opened_by_its_account(several, refused):
    """Avec deux comptes, l'enceinte doit savoir lequel ouvre la playlist."""
    asked = []

    def add(order, timeout):
        text = dict(order)["EnqueuedURIMetaData"]
        asked.append("real" if "SA_RINCON52231_X_#Svc52231-ab-Token" in text else "general")
        if refused and asked[-1] == "real":
            raise SoCoUPnPException("refused", "800", "")
        return {"NumTracksAdded": "19"}

    leader = SimpleNamespace(avTransport=SimpleNamespace(AddURIToQueue=add))
    account = {
        "key": APPLE,
        "service": "52231",
        "account": "12",
        "username": "X_#Svc52231-ab-Token",
        "several": "1" if several else "",
    }
    assert player.add_container(leader, {"type": "playlist", "id": "libraryplaylist:p.1"}, account, 1) == 19
    assert asked == (["real"] if several else []) + (["general"] if refused or not several else [])


async def test_history_and_current_track(hass, sonos, two, hass_ws_client, monkeypatch):
    other = resource("p1", service="1002")
    other["id"]["accountId"] = "12"
    sonos.account = {"history": [resource("p1", service="1002"), other]}
    found = (await ask(hass, hass_ws_client, "compte"))["result"]["recents"]
    assert [(x["id"], x["service"]) for x in found] == [("p1", f"{APPLE}@1"), ("p1", f"{APPLE}@12")]

    speaker = add_speaker(hass, hass.config_entries.async_entries(DOMAIN)[0])
    monkeypatch.setattr("custom_components.sonos_catalogue.player.crossfade", lambda ip, wanted=None: False)
    monkeypatch.setattr("custom_components.sonos_catalogue.player.service_number", lambda link: 204)
    for account, wanted in (("12", f"{APPLE}@12"), ("1", f"{APPLE}@1"), ("99", f"{APPLE}@1")):
        uri = f"x-sonos-http:song%3a1{account}.mp4?sid=204&flags=8232&sn={account}"
        hass.states.async_set(speaker, "playing", {"media_content_id": uri})
        monkeypatch.setattr(two, "linked", {k: c for k, c in two.linked.items() if c.key == APPLE})
        answer = (await ask(hass, hass_ws_client, "en_cours", enceinte=speaker))["result"]
        assert answer["service"] == wanted


async def test_options_show_the_service_once(hass, two):
    entry = hass.config_entries.async_entries(DOMAIN)[0]
    flow = await hass.config_entries.options.async_init(entry.entry_id)
    flow = await hass.config_entries.options.async_configure(flow["flow_id"], {"next_step_id": "services"})
    await hass.config_entries.options.async_configure(flow["flow_id"], {CONF_SERVICES: [APPLE]})
    await hass.async_block_till_done()
    assert list(entry.runtime_data.services) == [f"{APPLE}@1", f"{APPLE}@12"]
