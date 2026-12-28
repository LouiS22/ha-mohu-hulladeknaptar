"""Beállítás a felületről."""

import json
from pathlib import Path

import aiohttp
from homeassistant.data_entry_flow import FlowResultType
from homeassistant.util import dt as dt_util

from custom_components.mohu_hulladeknaptar.const import DOMAIN

from .conftest import days, row


async def _start(hass):
    return await hass.config_entries.flow.async_init(DOMAIN, context={"source": "user"})


async def _step(hass, flow, **data):
    return await hass.config_entries.flow.async_configure(flow["flow_id"], data)


async def test_full_flow(hass, server):
    first, second = days(dt_util.now().date(), 1, 2)
    server.rows = [row(first, "Kommunális"), row(second, "Szelektív")]
    flow = await _start(hass)
    flow = await _step(hass, flow, language="hu", verify_ssl=True)
    assert flow["step_id"] == "district"
    options = flow["data_schema"].schema["district"].config["options"]
    assert [o["value"] for o in options] == ["1011", "1152"]
    flow = await _step(hass, flow, district="1011")
    assert flow["step_id"] == "street"
    flow = await _step(hass, flow, street="Minta---utca")
    assert flow["step_id"] == "house"
    flow = await _step(hass, flow, house_number="10")
    assert flow["step_id"] == "types"
    flow = await _step(hass, flow, types=[])
    assert flow["errors"] == {"types": "no_types"}
    flow = await _step(hass, flow, types=["communal"])
    await hass.async_block_till_done()
    assert flow["type"] is FlowResultType.CREATE_ENTRY
    assert flow["title"] == "1011 Budapest, Minta utca 10"
    assert flow["options"]["excluded_types"] == ["selective"]
    # csak a kért fajta jelenik meg
    assert hass.states.get("sensor.1011_budapest_minta_utca_10_kommunalis_hulladek")
    assert not hass.states.get("sensor.1011_budapest_minta_utca_10_szelektiv_hulladek")
    # a lekérdezés pontosan a megadott címre ment
    assert server.calls[-1][1] == {"houseNumber": "10"}


async def test_errors(hass, server):
    flow = await _start(hass)
    server.error = aiohttp.ClientError("x")
    flow = await _step(hass, flow, language="hu", verify_ssl=True)
    assert flow["errors"] == {"base": "cannot_connect"}
    server.error = None
    flow = await _step(hass, flow, language="hu", verify_ssl=True)
    flow = await _step(hass, flow, district="1011")
    server.houses = '<option value="">Kérem, előbb válasszon közterületet</option>'
    flow = await _step(hass, flow, street="Minta---utca")
    assert flow["errors"] == {"base": "address_not_found"}


async def test_certificate_error(hass, server):
    from unittest.mock import Mock

    flow = await _start(hass)
    server.error = aiohttp.ClientConnectorCertificateError(Mock(), Exception("cert"))
    flow = await _step(hass, flow, language="hu", verify_ssl=True)
    assert flow["errors"] == {"base": "invalid_certificate"}


async def test_duplicate(hass, server, entry):
    server.rows = [row(dt_util.now().date(), "Kommunális")]
    flow = await _start(hass)
    flow = await _step(hass, flow, language="hu", verify_ssl=True)
    flow = await _step(hass, flow, district="1011")
    flow = await _step(hass, flow, street="Minta---utca")
    flow = await _step(hass, flow, house_number="10")
    assert flow["reason"] == "already_configured"


async def test_options_language_and_types(hass, server, entry):
    first, second = days(dt_util.now().date(), 1, 2)
    server.rows = [row(first, "Kommunális"), row(second, "Szelektív")]
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    assert hass.states.get("sensor.1011_budapest_minta_utca_10_szelektiv_hulladek")
    flow = await hass.config_entries.options.async_init(entry.entry_id)
    flow = await hass.config_entries.options.async_configure(
        flow["flow_id"],
        {"language": "en", "types": ["communal"], "reminder_start": "17:00:00", "reminder_end": "07:00:00"},
    )
    await hass.async_block_till_done()
    assert flow["type"] is FlowResultType.CREATE_ENTRY
    assert not hass.states.get("sensor.1011_budapest_minta_utca_10_szelektiv_hulladek")
    main = hass.states.get("sensor.1011_budapest_minta_utca_10_kovetkezo_szallitas")
    assert main.attributes["friendly_name"].endswith("Next collection")
    assert main.attributes["types"] == ["Mixed waste"]
    assert main.attributes["available_types"] == ["communal"]


def _translations():
    folder = Path(__file__).parents[1] / "custom_components" / DOMAIN / "translations"
    return [json.loads((folder / f"{name}.json").read_text("utf-8")) for name in ("hu", "en")]


def test_hungarian_whatever_the_system_language():
    hungarian, english = _translations()
    assert hungarian == english
    assert english["config"]["step"]["district"]["title"] == "Kerület"
    assert english["config"]["step"]["district_en"]["title"] == "District"


async def test_flow_starts_hungarian_and_switches_to_english(hass, server):
    hass.config.language = "en"
    texts = _translations()[1]["config"]
    server.rows = [row(dt_util.now().date(), "Kommunális")]
    flow = await _start(hass)
    assert flow["step_id"] == "user"
    server.error = aiohttp.ClientError("x")
    flow = await _step(hass, flow, language="en", verify_ssl=True)
    assert (flow["step_id"], flow["errors"]) == ("user_en", {"base": "cannot_connect_en"})
    assert flow["errors"]["base"] in texts["error"]
    server.error = None
    flow = await _step(hass, flow, language="en", verify_ssl=True)
    for step, data in (
        ("district_en", {"district": "1011"}),
        ("street_en", {"street": "Minta---utca"}),
        ("house_en", {"house_number": "10"}),
        ("types_en", {"types": ["communal"]}),
    ):
        assert flow["step_id"] == step
        assert step in texts["step"]
        flow = await _step(hass, flow, **data)
    await hass.async_block_till_done()
    assert flow["type"] is FlowResultType.CREATE_ENTRY
    options = await hass.config_entries.options.async_init(flow["result"].entry_id)
    assert options["step_id"] == "init_en"


async def test_default_entity_names_are_hungarian(hass, server, entry):
    hass.config.language = "en"
    server.rows = [row(dt_util.now().date(), "Kommunális")]
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    state = hass.states.get("sensor.1011_budapest_minta_utca_10_kovetkezo_szallitas")
    assert state.name.endswith("Következő szállítás")
    options = await hass.config_entries.options.async_init(entry.entry_id)
    assert options["step_id"] == "init"
