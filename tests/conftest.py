"""Faux compte Sonos : aucun test ne contacte Internet ni une enceinte."""

from __future__ import annotations

from typing import Any
from unittest.mock import patch

from homeassistant.const import CONF_EMAIL, CONF_PASSWORD
from homeassistant.setup import async_setup_component
import pytest
from pytest_homeassistant.common import MockConfigEntry

from custom_components.sonos_catalogue.catalogue import AMAZON, RADIO
from custom_components.sonos_catalogue.const import DOMAIN
from custom_components.sonos_catalogue.session import SonosAuthError, SonosError

ACCOUNT = {CONF_EMAIL: "test@example.com", CONF_PASSWORD: "secret"}


class FakeSession:
    """Remplace play.sonos.com."""

    def __init__(self) -> None:
        self.services = [AMAZON, RADIO, "com.unknown.sonos"]
        self.account: dict[str, Any] = {}
        self.playing: dict[str, Any] = {}
        self.others: list[dict[str, str]] = []  # autres comptes d'un service deja lie
        self.amazon_down = False
        self.site_down = False
        self.refused = False
        self.over = False
        self.ends_at = "2030-01-01T00:00:00.000Z"

    def export(self) -> dict[str, Any]:
        return {"cookies": {}, "fin": self.ends_at}

    async def open(self, email: str, password: str) -> None:
        if self.refused:
            raise SonosAuthError("identifiants refuses")

    async def logos(self, http: Any) -> dict[str, str]:
        return {} if self.site_down else {AMAZON: "https://example.com/amazon.png"}

    async def renew(self) -> bool:
        return not self.over

    async def get(self, path: str) -> Any:
        if self.site_down:
            raise SonosError("Sonos unreachable")
        if path.endswith("/households"):
            return {"households": [{"id": "Sonos_test", "ownerLuid": "9"}]}
        if path.endswith("/registrations"):
            linked = [
                {"integration-id": key, "service-id": number, "account-id": "1", "username": "u"}
                for number, key in enumerate(self.services, 1000)
            ]
            return [
                *(
                    {**r, **o}
                    for o in self.others
                    for r in linked
                    if r["integration-id"] == o["integration-id"]
                ),
                *linked,
            ]
        if "/services/16751367/accounts/9/" in path:
            return {"resources": self.account.get(path.split("/accounts/9/")[1].split("?")[0], [])}
        if path.endswith("/nowplaying"):
            return self.playing
        if self.amazon_down:
            raise SonosError("content : HTTP 503")
        if "/resources" in path and "followed" not in path:
            return {
                "total": 1,
                "items": [{"type": "ITEM_PLAYLIST", "title": "Matin", "id": {"objectId": "p1"}}],
            }
        return {}


@pytest.fixture
def sonos() -> Any:
    """Le faux compte, partage par tous les modules."""
    fake = FakeSession()
    with (
        patch("custom_components.sonos_catalogue.new_session", return_value=fake),
        patch("custom_components.sonos_catalogue.coordinator.new_session", return_value=fake),
        patch("custom_components.sonos_catalogue.config_flow.new_session", return_value=fake),
        patch("custom_components.sonos_catalogue.coordinator.fetch_logos", side_effect=fake.logos),
    ):
        yield fake


@pytest.fixture
def entry(hass: Any) -> MockConfigEntry:
    """Une integration deja configuree."""
    found = MockConfigEntry(domain=DOMAIN, data=ACCOUNT, title="Sonos Catalogue")
    found.add_to_hass(hass)
    return found


@pytest.fixture
async def ready(hass: Any, sonos: FakeSession, entry: MockConfigEntry) -> MockConfigEntry:
    """L'integration chargee."""
    assert await async_setup_component(hass, DOMAIN, {})
    await hass.async_block_till_done()
    return entry
