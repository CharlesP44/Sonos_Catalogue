"""Ecrans de configuration."""

from homeassistant.config_entries import SOURCE_USER
from homeassistant.data_entry_flow import FlowResultType
import pytest

from custom_components.sonos_catalogue.catalogue import AMAZON, RADIO
from custom_components.sonos_catalogue.const import CONF_SERVICES, DOMAIN

from .conftest import ACCOUNT


async def test_user(hass, sonos):
    result = await hass.config_entries.flow.async_init(DOMAIN, context={"source": SOURCE_USER})
    assert result["type"] is FlowResultType.FORM
    result = await hass.config_entries.flow.async_configure(result["flow_id"], ACCOUNT)
    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert result["data"] == ACCOUNT


@pytest.mark.parametrize(
    ("change", "error"),
    [
        ({"refused": True}, "invalid_auth"),
        ({"site_down": True}, "cannot_connect"),
        ({"services": ["com.spotify.sonos"]}, "no_service"),
    ],
)
async def test_errors(hass, sonos, change, error):
    vars(sonos).update(change)
    result = await hass.config_entries.flow.async_init(DOMAIN, context={"source": SOURCE_USER})
    result = await hass.config_entries.flow.async_configure(result["flow_id"], ACCOUNT)
    assert result["errors"] == {"base": error}


async def test_options(hass, sonos, ready):
    result = await hass.config_entries.options.async_init(ready.entry_id)
    result = await hass.config_entries.options.async_configure(result["flow_id"], {CONF_SERVICES: []})
    assert result["errors"] == {"base": "choose_one"}
    result = await hass.config_entries.options.async_configure(result["flow_id"], {CONF_SERVICES: [RADIO]})
    await hass.async_block_till_done()
    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert list(ready.runtime_data.services) == [RADIO]
    assert AMAZON in ready.runtime_data.linked
