"""Ecrans de configuration."""

from homeassistant.config_entries import SOURCE_REAUTH, SOURCE_USER
from homeassistant.const import CONF_EMAIL, CONF_PASSWORD
from homeassistant.data_entry_flow import FlowResultType
import pytest

from custom_components.sonos_catalogue.catalogue import AMAZON, RADIO
from custom_components.sonos_catalogue.const import CONF_KEEP, CONF_SERVICES, DOMAIN
from custom_components.sonos_catalogue.session import SonosSessionExpired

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
    assert result["menu_options"] == ["services", "diagnostics"]
    result = await hass.config_entries.options.async_configure(
        result["flow_id"], {"next_step_id": "services"}
    )
    result = await hass.config_entries.options.async_configure(result["flow_id"], {CONF_SERVICES: []})
    assert result["errors"] == {"base": "choose_one"}
    result = await hass.config_entries.options.async_configure(result["flow_id"], {CONF_SERVICES: [RADIO]})
    await hass.async_block_till_done()
    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert list(ready.runtime_data.services) == [RADIO]
    assert AMAZON in ready.runtime_data.linked


async def test_password_not_kept(hass, sonos):
    result = await hass.config_entries.flow.async_init(DOMAIN, context={"source": SOURCE_USER})
    result = await hass.config_entries.flow.async_configure(result["flow_id"], {**ACCOUNT, CONF_KEEP: False})
    assert result["data"] == {CONF_EMAIL: ACCOUNT[CONF_EMAIL]}


async def test_reconfigure(hass, sonos, ready):
    """Oublier le mot de passe, puis le garder a nouveau."""
    for keep in (False, True):
        result = await ready.start_reconfigure_flow(hass)
        assert result["step_id"] == "reconfigure"
        result = await hass.config_entries.flow.async_configure(
            result["flow_id"], {CONF_PASSWORD: "nouveau", CONF_KEEP: keep}
        )
        assert result["reason"] == "reconfigure_successful"
        await hass.async_block_till_done()
        assert ready.data.get(CONF_PASSWORD) == ("nouveau" if keep else None)
        assert ready.state.name == "LOADED"


@pytest.mark.parametrize("during_check", [True, False])
async def test_session_lost_without_password(hass, sonos, ready, during_check):
    """Sans mot de passe garde, Home Assistant le redemande une seule fois."""
    hass.config_entries.async_update_entry(ready, data={CONF_EMAIL: ACCOUNT[CONF_EMAIL]})
    sonos.over = True
    coordinator = ready.runtime_data

    async def expired():
        raise SonosSessionExpired("access denied")

    for _ in range(2):
        if during_check:
            await coordinator.async_refresh()
        else:
            with pytest.raises(Exception, match="not kept"):
                await coordinator.async_call(expired)
        await hass.async_block_till_done()
    flows = hass.config_entries.flow.async_progress()
    assert [f["context"]["source"] for f in flows] == [SOURCE_REAUTH]
    sonos.over = False
    result = await hass.config_entries.flow.async_configure(
        flows[0]["flow_id"], {CONF_PASSWORD: "secret", CONF_KEEP: False}
    )
    assert result["reason"] == "reauth_successful"
    await hass.async_block_till_done()
    assert CONF_PASSWORD not in ready.data


async def test_button_without_password(hass, sonos, ready):
    """Le test prolonge la session : il ne demande rien si elle est valide."""
    hass.config_entries.async_update_entry(ready, data={CONF_EMAIL: ACCOUNT[CONF_EMAIL]})
    await ready.runtime_data.async_test_login()
    assert ready.runtime_data.stats["test_connexion"] == "ok"
    assert not hass.config_entries.flow.async_progress()
