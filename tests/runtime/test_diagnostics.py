"""Diagnostics download."""

from __future__ import annotations

import json
from datetime import timedelta
from typing import Any

import pytest
from homeassistant.components.recorder import Recorder
from homeassistant.core import HomeAssistant, State
from homeassistant.helpers import entity_registry as er
from homeassistant.util import dt as dt_util
from pytest_homeassistant_custom_component.common import MockConfigEntry
from pytest_homeassistant_custom_component.components.recorder.common import async_wait_recording_done

from custom_components.heat_ledger import diagnostics
from custom_components.heat_ledger.diagnostics import MAX_DAYS, _row, async_get_config_entry_diagnostics

from .common import BOILER, LIVING_DEMAND, PUMP, later, next_interval, setup

pytestmark = pytest.mark.usefixtures("inputs")


@pytest.fixture
def mock_recorder_before_hass(async_test_recorder: Any) -> None:
    """The recorder's database has to be prepared before Home Assistant is; tests asking for recorder_mock get it."""


async def test_diagnostics_of_a_running_plant(hass: HomeAssistant, entry: MockConfigEntry, freezer) -> None:
    await setup(hass, entry)
    hass.states.async_set(BOILER, "110.0", {"unit_of_measurement": "kWh"})
    await next_interval(hass, freezer)

    result = await async_get_config_entry_diagnostics(hass, entry)
    json.dumps(result)  # the download is JSON

    assert next(iter(result)) == "notice"  # the first thing in the file
    assert result["loaded"] is True
    assert result["versions"]["heat_ledger"]
    assert {s["id"] for s in result["subentries"]} == {s.subentry_id for s in entry.subentries.values()}
    assert result["inputs"][BOILER] == {
        "read_as": "energy",
        "state": "110.0",
        "unit": "kWh",
        "hvac_action": None,
        "last_changed": hass.states.get(BOILER).last_changed.isoformat(),
    }
    assert result["inputs"][PUMP]["read_as"] == "bool"
    assert result["inputs"][LIVING_DEMAND]["read_as"] == "percent"
    assert result["consumers"]["living"]["level"] == "estimated"
    assert result["circuits"]["ground_floor"]["total_kwh"] == pytest.approx(10.0)
    assert result["ledger"]["version"] == 1
    assert result["blocked_by"] == []
    assert result["history"] is None  # no recorder


async def test_diagnostics_of_a_plant_that_did_not_load(hass: HomeAssistant, entry: MockConfigEntry) -> None:
    result = await async_get_config_entry_diagnostics(hass, entry)
    assert next(iter(result)) == "notice"
    assert result["loaded"] is False
    assert len(result["subentries"]) == len(entry.subentries)


async def test_history_of_the_inputs_and_the_own_entities(
    recorder_mock: Recorder, hass: HomeAssistant, entry: MockConfigEntry, freezer
) -> None:
    await setup(hass, entry)
    hass.states.async_set(BOILER, "105.0", {"unit_of_measurement": "kWh"})
    hass.states.async_set(PUMP, "off")
    await later(hass, freezer, 60)
    hass.states.async_set(BOILER, "110.0", {"unit_of_measurement": "kWh"})
    await next_interval(hass, freezer)
    await async_wait_recording_done(hass)

    result = await async_get_config_entry_diagnostics(hass, entry)
    json.dumps(result)
    history = result["history"]

    assert [state for _, state in history["states"][BOILER]] == ["105.0", "110.0"]
    assert [state for _, state in history["states"][PUMP]] == ["off"]
    (first, _), (second, _) = history["states"][BOILER]
    assert second - first == pytest.approx(60, abs=1)
    own = {e.entity_id for e in er.async_entries_for_config_entry(er.async_get(hass), entry.entry_id)}
    assert own
    assert own <= set(history["states"])  # the counters and the account, for comparing a replay with them
    assert history["home_assistant_starts"]
    assert history["days"] == recorder_mock.keep_days  # 10 unless set otherwise
    assert history["truncated"] == {}


async def test_history_covers_what_the_recorder_keeps_up_to_a_month(
    recorder_mock: Recorder, hass: HomeAssistant, entry: MockConfigEntry, freezer, monkeypatch
) -> None:
    await setup(hass, entry)
    monkeypatch.setattr(recorder_mock, "keep_days", 3)
    history = (await async_get_config_entry_diagnostics(hass, entry))["history"]
    assert history["days"] == 3
    assert dt_util.parse_datetime(history["end"]) - dt_util.parse_datetime(history["start"]) == timedelta(days=3)

    monkeypatch.setattr(recorder_mock, "keep_days", 365)
    assert (await async_get_config_entry_diagnostics(hass, entry))["history"]["days"] == MAX_DAYS


async def test_history_keeps_the_latest_rows_of_a_busy_entity(
    recorder_mock: Recorder, hass: HomeAssistant, entry: MockConfigEntry, freezer, monkeypatch
) -> None:
    await setup(hass, entry)
    for value in ("101.0", "102.0", "103.0", "104.0"):
        hass.states.async_set(BOILER, value, {"unit_of_measurement": "kWh"})
        await later(hass, freezer, 60)
    await async_wait_recording_done(hass)
    monkeypatch.setattr(diagnostics, "MAX_ROWS", 2)

    history = (await async_get_config_entry_diagnostics(hass, entry))["history"]
    assert [state for _, state in history["states"][BOILER]] == ["103.0", "104.0"]
    assert history["truncated"][BOILER] == 2


def test_a_climate_row_keeps_what_the_split_reads() -> None:
    state = State(
        "climate.living",
        "heat",
        {"hvac_action": "heating", "current_temperature": 20.5, "temperature": 21, "friendly_name": "Living"},
    )
    assert _row(state) == [
        round(state.last_updated_timestamp, 3),
        "heat",
        {"hvac_action": "heating", "current_temperature": 20.5, "temperature": 21, "target_temp_low": None},
    ]
    assert _row(State("sensor.boiler", "12.5", {"unit_of_measurement": "kWh"}))[1:] == ["12.5"]
