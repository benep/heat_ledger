"""Levels and the hint for the next improvement."""

from __future__ import annotations

import pytest

from custom_components.heat_ledger.engine import (
    ActiveMethod,
    CircuitSpec,
    ConsumerSpec,
    Demand,
    DemandMethod,
    Level,
    PlantSpec,
    Size,
    SizeMethod,
    SourceSpec,
    circuit_basis,
    consumer_basis,
)

SOURCE = SourceSpec("s", "sensor.s")
PLANT = PlantSpec(
    (SOURCE,),
    circuits=(CircuitSpec("plain"), CircuitSpec("pumped", ActiveMethod.PUMP, "pump")),
)


@pytest.mark.parametrize(
    ("consumer", "level", "hint"),
    [
        (ConsumerSpec("x", "plain"), Level.ESTIMATED, "demand_hvac_action"),
        # The setting of a thermostatic head is never suggested; with one, a thermostat still is.
        (ConsumerSpec("x", "plain", Size(), Demand(setting=2)), Level.ESTIMATED, "demand_hvac_action"),
        (
            ConsumerSpec("x", "plain", Size(), Demand(DemandMethod.VALVE, "v")),
            Level.ESTIMATED,
            "size_area",
        ),
        (
            ConsumerSpec("x", "plain", Size(), Demand(DemandMethod.PERCENT, "p")),
            Level.ESTIMATED,
            "size_area",
        ),
        (
            ConsumerSpec("x", "plain", Size(SizeMethod.NOMINAL_POWER, 900), Demand(DemandMethod.VALVE, "v")),
            Level.ESTIMATED,
            "circuit_pump",
        ),
        (
            ConsumerSpec("x", "pumped", Size(SizeMethod.NOMINAL_POWER, 900), Demand(DemandMethod.VALVE, "v")),
            Level.ESTIMATED,
            None,
        ),
        # Hot water: on/off is all a pump can say, no circuit; the hint goes to the charging power.
        (
            ConsumerSpec("dhw", None, Size(), Demand(DemandMethod.ON_OFF, "p"), hot_water=True),
            Level.ESTIMATED,
            "size_nominal_power",
        ),
        (ConsumerSpec("act", "plain", Size(), Demand(DemandMethod.ON_OFF, "p")), Level.ESTIMATED, "size_area"),
        (ConsumerSpec("m", meter_key="meter"), Level.MEASURED, None),
        # Hot water sized by area (not offered, but possible in stored data): no crash, nothing to suggest.
        (
            ConsumerSpec("dhw", None, Size(SizeMethod.AREA, 2), Demand(DemandMethod.ON_OFF, "p"), hot_water=True),
            Level.ESTIMATED,
            None,
        ),
    ],
)
def test_basis(consumer, level, hint):
    basis = consumer_basis(PLANT, consumer)
    assert basis.level is level
    assert basis.next_improvement == hint


def test_methods_are_listed():
    consumer = ConsumerSpec("x", "pumped", Size(SizeMethod.AREA, 12), Demand(DemandMethod.PERCENT, "p"))
    assert consumer_basis(PLANT, consumer).methods == {"size": "area", "demand": "percent", "circuit": "pump"}


def test_the_setting_of_a_thermostatic_head_is_listed_and_ranks_above_always():
    head = consumer_basis(PLANT, ConsumerSpec("h", "plain", Size(), Demand(setting=3)))
    assert head.methods["demand"] == "setting"
    always = consumer_basis(PLANT, ConsumerSpec("a", "plain"))
    assert circuit_basis([head, always]).methods["demand"] == "always"  # a sum is as rough as its roughest part
