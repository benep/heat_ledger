"""Diagnostics download: everything needed to reproduce a split, for bug reports.

Contains the plant as configured, the stored state of the ledger, the current state of every input entity and, with
the recorder, the recorded states of the inputs and of Heat Ledger's own entities over the last days, so the split can
be replayed from the download alone. It holds no credentials and no entity the plant does not read; entity IDs and
names (rooms, devices) are included, as in the diagnostics of most integrations.
"""

from __future__ import annotations

import logging
from datetime import timedelta
from typing import Any

from homeassistant.const import __version__ as HA_VERSION
from homeassistant.core import HomeAssistant, State
from homeassistant.helpers import entity_registry as er
from homeassistant.loader import async_get_integration
from homeassistant.util import dt as dt_util

from . import HeatLedgerConfigEntry
from .const import DOMAIN
from .engine import consumer_basis
from .runtime import HeatLedgerRuntime

_LOGGER = logging.getLogger(__name__)

# As many days as the recorder keeps (10 unless set otherwise), at most this many: the file grows with every day.
MAX_DAYS = 30
# A sensor may report every few seconds: of an entity with more rows, the latest are kept.
MAX_ROWS = 50_000
# What a climate entity tells the split: hvac_action, or without it the temperatures (model._wants_heat).
CLIMATE_ATTRIBUTES = ("hvac_action", "current_temperature", "temperature", "target_temp_low")
# The first thing in the file: Home Assistant downloads it without asking, so this is the only place to say it.
NOTICE = (
    "This file contains what your thermostats, meters and pumps recorded over the last days (as many as your recorder "
    f"keeps, up to {MAX_DAYS}), which shows when you heated. Do not attach it to a public issue or post; share it only "
    "in a private way."
)


async def async_get_config_entry_diagnostics(hass: HomeAssistant, entry: HeatLedgerConfigEntry) -> dict[str, Any]:
    integration = await async_get_integration(hass, DOMAIN)
    result: dict[str, Any] = {
        "notice": NOTICE,
        "versions": {"heat_ledger": str(integration.version), "home_assistant": HA_VERSION},
        "language": hass.config.language,
        "data": dict(entry.data),
        "options": dict(entry.options),
        "subentries": [
            {"id": s.subentry_id, "type": s.subentry_type, "title": s.title, "data": dict(s.data)}
            for s in entry.subentries.values()
        ],
    }
    runtime = getattr(entry, "runtime_data", None)
    if runtime is None:  # not loaded, e.g. after a setup error
        result["loaded"] = False
        return result

    ledger = runtime.ledger
    result["loaded"] = True
    result["inputs"] = {}
    for entity_id, kind in sorted(runtime.kinds.items()):
        state = hass.states.get(entity_id)
        result["inputs"][entity_id] = {
            "read_as": str(kind),
            "state": state.state if state else None,
            "unit": state.attributes.get("unit_of_measurement") if state else None,
            "hvac_action": state.attributes.get("hvac_action") if state else None,
            "last_changed": state.last_changed.isoformat() if state else None,
        }
        if state and state.domain == "climate":
            # Without hvac_action, whether it heats is told by these (model._wants_heat).
            for attribute in ("current_temperature", "temperature", "target_temp_low"):
                result["inputs"][entity_id][attribute] = state.attributes.get(attribute)
    result["consumers"] = {
        c.id: {
            "total_kwh": ledger.consumer_total(c.id),
            "level": str((basis := consumer_basis(runtime.plant, c)).level),
            "basis": basis.methods,
            "next_improvement": basis.next_improvement,
        }
        for c in runtime.plant.consumers
    }
    result["circuits"] = {c.id: {"total_kwh": ledger.circuit_total(c.id)} for c in runtime.plant.circuits}
    result["account_kwh"] = ledger.account_total
    result["blocked_by"] = list(ledger.blocked_by)
    result["ledger"] = ledger.to_dict()
    result["backfill"] = runtime.backfill
    result["history"] = await _async_history(hass, entry, runtime)
    return result


async def _async_history(
    hass: HomeAssistant, entry: HeatLedgerConfigEntry, runtime: HeatLedgerRuntime
) -> dict[str, Any] | None:
    """The recorded states of the inputs and of Heat Ledger's own entities over the days the recorder keeps (at most
    MAX_DAYS), every change with its time in seconds since 1970 (UTC), and when Home Assistant started meanwhile. None
    without the recorder; a failure is reported in the download instead of failing it."""
    if "recorder" not in hass.config.components:
        return None
    from homeassistant.components.recorder import get_instance, history

    from .backfill import recorder_starts

    instance = get_instance(hass)
    days = min(instance.keep_days, MAX_DAYS)
    end = dt_util.utcnow()
    start = end - timedelta(days=days)
    own = [e.entity_id for e in er.async_entries_for_config_entry(er.async_get(hass), entry.entry_id)]
    entity_ids = sorted({*runtime.kinds, *own})

    def read() -> dict[str, list[State]]:
        # Every change, also of an attribute (hvac_action is one), with the state at the start.
        return history.get_significant_states(hass, start, end, entity_ids, None, True, False, False, False)

    try:
        states = await instance.async_add_executor_job(read)
        starts = await instance.async_add_executor_job(recorder_starts, hass, start)
    except Exception as err:  # the rest of the download is still worth having
        _LOGGER.warning("%s: the recorded states could not be read for the diagnostics", entry.title, exc_info=True)
        return {"error": repr(err)}
    truncated = {entity_id: len(rows) - MAX_ROWS for entity_id, rows in states.items() if len(rows) > MAX_ROWS}
    return {
        "days": days,
        "start": start.isoformat(),
        "end": end.isoformat(),
        "home_assistant_starts": [dt_util.utc_from_timestamp(t).isoformat() for t in starts],
        "truncated": dict(sorted(truncated.items())),
        "states": {
            entity_id: [_row(state) for state in rows[-MAX_ROWS:]] for entity_id, rows in sorted(states.items())
        },
    }


def _row(state: State) -> list[Any]:
    """[time, state], for a climate entity with the attributes the split reads."""
    row: list[Any] = [round(state.last_updated_timestamp, 3), state.state]
    if state.entity_id.startswith("climate."):  # a recorded state has no domain
        row.append({name: state.attributes.get(name) for name in CLIMATE_ATTRIBUTES})
    return row
