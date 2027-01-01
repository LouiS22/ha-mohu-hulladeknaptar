"""Entitások, emlékeztető, mentett naptár."""

from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo

import aiohttp
from homeassistant.config_entries import ConfigEntryState
from homeassistant.helpers import issue_registry as ir
import pytest
from pytest_homeassistant.common import async_fire_time_changed

from custom_components.mohu_hulladeknaptar.const import DOMAIN

from .conftest import row

TZ = ZoneInfo("Europe/Budapest")
P = "1011_budapest_minta_utca_10_"
MON, WED = date(2027, 1, 4), date(2027, 1, 6)

pytestmark = pytest.mark.usefixtures("budapest_time")


async def _setup(hass, entry):
    ok = await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    return ok


async def _at(hass, freezer, *when):
    moment = datetime(*when, tzinfo=TZ)
    freezer.move_to(moment)
    async_fire_time_changed(hass, moment)
    await hass.async_block_till_done()


async def test_reminder_cycle(hass, server, entry, freezer):
    freezer.move_to(datetime(2027, 1, 3, 12, tzinfo=TZ))
    server.rows = [row(MON, "Kommunális", "Szelektív"), row(WED, "Kommunális")]
    assert await _setup(hass, entry)

    main = hass.states.get(f"sensor.{P}kovetkezo_szallitas")
    assert main.state == "2027-01-04"
    assert main.attributes["days"] == 1
    assert main.attributes["types"] == ["Kommunális hulladék", "Szelektív hulladék"]
    assert main.attributes["switch_entity"] == f"switch.{P}kiteve"
    due, out = f"binary_sensor.{P}ki_kell_tenni", f"switch.{P}kiteve"
    assert hass.states.get(due).state == "off"

    await _at(hass, freezer, 2027, 1, 3, 18, 0, 0)
    assert hass.states.get(due).state == "on"
    await hass.services.async_call("switch", "turn_on", {"entity_id": out}, blocking=True)
    assert hass.states.get(due).state == "off"
    assert hass.states.get(out).state == "on"

    # a jelölés újratöltés után is megmarad
    assert await hass.config_entries.async_reload(entry.entry_id)
    await hass.async_block_till_done()
    assert hass.states.get(out).state == "on"

    # reggel 8-tól már a szerdai szállítás a soros
    await _at(hass, freezer, 2027, 1, 4, 8, 0, 0)
    assert hass.states.get(out).state == "off"
    assert hass.states.get(f"sensor.{P}kovetkezo_szallitas").attributes["target_date"] == "2027-01-06"
    await _at(hass, freezer, 2027, 1, 5, 0, 0, 1)
    assert hass.states.get(f"sensor.{P}kovetkezo_szallitas").state == "2027-01-06"
    assert hass.states.get(f"sensor.{P}szelektiv_hulladek").state == "unknown"


async def test_calendar(hass, server, entry, freezer):
    freezer.move_to(datetime(2027, 1, 3, 12, tzinfo=TZ))
    server.rows = [row(MON, "Kommunális", "Szelektív"), row(WED, "Kommunális")]
    assert await _setup(hass, entry)
    answer = await hass.services.async_call(
        "calendar", "get_events",
        {"entity_id": f"calendar.{P}hulladeknaptar", "start_date_time": "2027-01-04 00:00:00",
         "end_date_time": "2027-01-06 00:00:00"},
        blocking=True, return_response=True,
    )
    events = answer[f"calendar.{P}hulladeknaptar"]["events"]
    assert [(e["start"], e["summary"]) for e in events] == [
        ("2027-01-04", "Kommunális hulladék"), ("2027-01-04", "Szelektív hulladék")]


async def test_outage_keeps_calendar_and_raises_issue(hass, server, entry, freezer):
    freezer.move_to(datetime(2027, 1, 3, 12, tzinfo=TZ))
    server.rows = [row(MON, "Kommunális"), row(date(2027, 1, 11), "Kommunális")]
    assert await _setup(hass, entry)
    server.error = aiohttp.ClientError("x")
    await _at(hass, freezer, 2027, 1, 4, 1, 0, 0)
    assert hass.states.get(f"sensor.{P}kovetkezo_szallitas").state == "2027-01-04"
    issue = (DOMAIN, f"source_unavailable_{entry.entry_id}")
    assert not ir.async_get(hass).async_get_issue(*issue)
    await _at(hass, freezer, 2027, 1, 7, 13, 0, 0)
    assert hass.states.get(f"sensor.{P}kovetkezo_szallitas").state == "2027-01-11"
    assert ir.async_get(hass).async_get_issue(*issue)
    # internet nélküli újraindulás
    assert await hass.config_entries.async_reload(entry.entry_id)
    await hass.async_block_till_done()
    assert hass.states.get(f"sensor.{P}kovetkezo_szallitas").state == "2027-01-11"
    server.error = None
    await _at(hass, freezer, 2027, 1, 7, 15, 0, 0)
    assert not ir.async_get(hass).async_get_issue(*issue)
    # a régi nap a naptárban marad, a megszűnt jövőbeli nem
    server.rows = [row(date(2027, 1, 12), "Kommunális")]
    await _at(hass, freezer, 2027, 1, 8, 5, 0, 0)
    pickups = hass.states.get(f"sensor.{P}kovetkezo_szallitas").attributes["pickups"]
    assert [p["date"] for p in pickups] == ["2027-01-04", "2027-01-12"]


async def test_new_type_appears(hass, server, entry, freezer):
    freezer.move_to(datetime(2027, 3, 1, 12, tzinfo=TZ))
    server.rows = [row(date(2027, 3, 3), "Kommunális")]
    assert await _setup(hass, entry)
    server.rows.append(row(date(2027, 3, 5), "Zöld"))
    await _at(hass, freezer, 2027, 3, 2, 1, 0, 0)
    assert hass.states.get(f"sensor.{P}kerti_zoldhulladek").state == "2027-03-05"


async def test_no_data_retries(hass, server, entry):
    server.error = aiohttp.ClientError("x")
    assert not await _setup(hass, entry)
    assert entry.state is ConfigEntryState.SETUP_RETRY
    assert "Nem sikerült lekérdezni a naptárt" in entry.reason


async def test_two_addresses_stay_separate(hass, server, entry, freezer):
    from pytest_homeassistant.common import MockConfigEntry

    from .conftest import ADDRESS, OPTIONS

    freezer.move_to(datetime(2027, 1, 3, 12, tzinfo=TZ))
    server.rows = [row(MON, "Kommunális")]
    assert await _setup(hass, entry)
    server.rows = [row(WED, "Szelektív")]
    other = MockConfigEntry(domain=DOMAIN, title="1152 Budapest, Minta utca 12/A",
                            data={**ADDRESS, "district": "1152", "house_number": "12/A"}, options=OPTIONS)
    other.add_to_hass(hass)
    assert await _setup(hass, other)
    one = hass.states.get(f"sensor.{P}kovetkezo_szallitas")
    two = hass.states.get("sensor.1152_budapest_minta_utca_12_a_kovetkezo_szallitas")
    assert [p["date"] for p in one.attributes["pickups"]] == ["2027-01-04"]
    assert [p["date"] for p in two.attributes["pickups"]] == ["2027-01-06"]


async def test_card_and_diagnostics(hass, server, entry, freezer, hass_client):
    from custom_components.mohu_hulladeknaptar.diagnostics import (
        async_get_config_entry_diagnostics,
    )

    freezer.move_to(datetime(2027, 1, 3, 12, tzinfo=TZ))
    server.rows = [row(MON, "Kommunális")]
    assert await _setup(hass, entry)
    client = await hass_client()
    answer = await client.get(f"/{DOMAIN}/mohu-hulladeknaptar-cards.js")
    assert answer.status == 200
    assert "customCards" in await answer.text()
    info = await async_get_config_entry_diagnostics(hass, entry)
    assert "Minta" not in str(info)


def _scripts(hass):
    """A kártyák betöltött szkriptjei az új és a régi böngészőknek."""
    from homeassistant.components.frontend import (
        DATA_EXTRA_JS_URL_ES5,
        DATA_EXTRA_MODULE_URL,
    )

    return [
        url
        for key in (DATA_EXTRA_MODULE_URL, DATA_EXTRA_JS_URL_ES5)
        for url in hass.data[key].urls
        if DOMAIN in url
    ]


async def test_cards_follow_the_entry(hass, server, entry, freezer):
    """A kártyák szkriptje a címmel együtt jön és megy."""
    freezer.move_to(datetime(2027, 1, 3, 12, tzinfo=TZ))
    server.rows = [row(MON, "Kommunális")]
    assert await _setup(hass, entry)
    assert len(_scripts(hass)) == 2
    assert await hass.config_entries.async_reload(entry.entry_id)
    assert len(_scripts(hass)) == 2
    assert await hass.config_entries.async_unload(entry.entry_id)
    assert _scripts(hass) == []


async def test_remove_deletes_saved(hass, server, entry, hass_storage):
    from homeassistant.util import dt as dt_util

    server.rows = [row(dt_util.now().date() + timedelta(days=1), "Kommunális")]
    assert await _setup(hass, entry)
    assert f"{DOMAIN}.{entry.entry_id}" in hass_storage
    await hass.config_entries.async_remove(entry.entry_id)
    await hass.async_block_till_done()
    assert f"{DOMAIN}.{entry.entry_id}" not in hass_storage


async def test_reminder_with_seconds(hass, server, entry, freezer):
    freezer.move_to(datetime(2027, 1, 3, 12, tzinfo=TZ))
    hass.config_entries.async_update_entry(entry, options={**entry.options, "reminder_start": "18:00:30"})
    server.rows = [row(MON, "Kommunális")]
    assert await _setup(hass, entry)
    await _at(hass, freezer, 2027, 1, 3, 18, 0, 0)
    assert hass.states.get(f"binary_sensor.{P}ki_kell_tenni").state == "off"
    await _at(hass, freezer, 2027, 1, 3, 18, 0, 30)
    assert hass.states.get(f"binary_sensor.{P}ki_kell_tenni").state == "on"
    await hass.services.async_call("switch", "turn_on", {"entity_id": f"switch.{P}kiteve"}, blocking=True)
    await hass.services.async_call("switch", "turn_off", {"entity_id": f"switch.{P}kiteve"}, blocking=True)
    assert hass.states.get(f"binary_sensor.{P}ki_kell_tenni").state == "on"


async def test_saved_calendar_of_older_version_is_kept(hass, server, entry, freezer, hass_storage):
    freezer.move_to(datetime(2027, 1, 3, 12, tzinfo=TZ))
    key = f"{DOMAIN}.{entry.entry_id}"
    hass_storage[key] = {"version": 1, "key": key, "data": {
        "pickups": {"2027-01-04": ["communal"]}, "types": ["communal"],
        "last_success": "2027-01-03T08:00:00+00:00", "marked": ["2027-01-04"]}}
    server.error = aiohttp.ClientError("x")
    assert await _setup(hass, entry)
    assert hass.states.get(f"switch.{P}kiteve").state == "on"
    assert hass_storage[key]["data"]["address"] == "mohu_budapest|1011|Minta---utca|10"


async def test_every_icon_is_defined(hass, server, entry):
    from homeassistant.helpers import entity_registry as er
    from homeassistant.helpers.icon import async_get_icons
    from homeassistant.util import dt as dt_util

    server.rows = [row(dt_util.now().date(), "Kommunális", "Szelektív", "Zöld", "Konyhai", "Lom")]
    assert await _setup(hass, entry)
    icons = (await async_get_icons(hass, "entity", {DOMAIN}))[DOMAIN]
    for item in er.async_entries_for_config_entry(er.async_get(hass), entry.entry_id):
        if item.translation_key != "last_success":
            assert icons[item.domain][item.translation_key]["default"].startswith("mdi:")
