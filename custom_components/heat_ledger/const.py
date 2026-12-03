"""Constants shared by the config flow, the model and the runtime.

The keys below are the stored format of the config entry and its subentries. Changing one needs a migration.
"""

from __future__ import annotations

from datetime import timedelta
from typing import Final

DOMAIN: Final = "heat_ledger"

INTERVAL: Final = timedelta(minutes=5)
STORAGE_VERSION: Final = 1
STORAGE_SAVE_DELAY: Final = 30  # seconds; the state is also saved on shutdown

# Main entry (the plant), in options so it can change without removing the entry.
CONF_LOSS_KW: Final = "loss_kw"
# Main entry, in data: chosen in the first setup, the days before it are calculated from the recorder once.
CONF_BACKFILL: Final = "backfill"
# Main entry, in data: chosen as well, the time before is estimated from the hourly statistics, very roughly.
CONF_ESTIMATE: Final = "estimate"

# Subentry types
SUBENTRY_SOURCE: Final = "source"
SUBENTRY_CIRCUIT: Final = "circuit"
SUBENTRY_CONSUMER: Final = "consumer"

# Source subentry
CONF_ENTITY: Final = "entity_id"  # cumulative reading; energy units are converted to kWh
CONF_QUANTITY: Final = "quantity"  # what the reading counts; missing means heat
QUANTITY_HEAT: Final = "heat"  # heat, already converted (heat meter, heat output of a heat pump)
QUANTITY_INPUT: Final = "input"  # energy input before conversion (gas, oil, electricity), needs a factor
QUANTITIES: Final = (QUANTITY_HEAT, QUANTITY_INPUT)
CONF_FACTOR: Final = "factor"  # input only: kWh heat per unit of the reading (per kWh for energy readings)
CONF_UNIT: Final = "unit"  # input only: unit of the reading when it was set up, the one the factor refers to

# Circuit subentry
CONF_PUMP_ENTITY: Final = "pump_entity_id"  # binary sensor, optional: without it the circuit is always active

# Consumer subentry
CONF_KIND: Final = "kind"
KIND_RADIATOR: Final = "radiator"
KIND_HOT_WATER: Final = "hot_water"
KINDS: Final = (KIND_RADIATOR, KIND_HOT_WATER)
CONF_CIRCUIT: Final = "circuit"  # subentry ID of the circuit, radiators only
CONF_DEMAND_ENTITY: Final = "demand_entity_id"
CONF_DEMAND_TYPE: Final = "demand_type"  # engine.DemandMethod value; "always" without an entity
CONF_SIZE_TYPE: Final = "size_type"  # engine.SizeMethod value
CONF_SIZE_VALUE: Final = "size_value"  # W for nominal power, m² for area
CONF_METER_ENTITY: Final = "meter_entity_id"  # heat meter: measured, replaces the estimate
# Room heating with a mechanical thermostat (no demand entity): the setting 1 to 5 of its head (engine.setting_share).
CONF_HEAD_SETTING: Final = "head_setting"
# Circuit and hot water: the power of the pump, read only by the estimate of older periods (binary sensors have no
# statistics).
CONF_HISTORY_ENTITY: Final = "history_entity_id"

# Entity translation keys (strings.json: entity.sensor.<key>)
TRANSLATION_HEAT: Final = "heat"  # energy counter of a consumer or a circuit
TRANSLATION_SOURCE_HEAT: Final = "source_heat"  # heat of a source whose reading is energy input
TRANSLATION_ACCOUNT: Final = "account"  # diagnostic: heat not yet assigned

# State attributes of the counters
ATTR_LEVEL: Final = "level"  # engine.Level value
# How a split result is computed, one attribute per factor (method, as in engine/spec.py); left out when measured.
ATTR_DEMAND: Final = "demand"
ATTR_SIZE: Final = "size"
ATTR_CIRCUIT: Final = "circuit"
ATTR_NEXT_IMPROVEMENT: Final = "next_improvement"  # e.g. "demand_percent", or None
ATTR_BY_SOURCE: Final = "by_source"  # dict source name -> kWh
ATTR_BLOCKED_BY: Final = "blocked_by"  # account sensor: entity IDs that stop the split right now
