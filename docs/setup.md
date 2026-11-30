# Setup

The setup asks four short questions, in the direction the heat flows: from the heat source, through the pumps, to the
rooms. Everything can be changed and added later.

```mermaid
flowchart LR
    N["1. Name"] --> S["2. Heat source"]
    S -->|counts heat| P["3. Pumps"]
    S -->|counts gas, oil or electricity| F["2b. Factor"] --> P
    P --> T["4. Room heating"] --> A["Areas"]
```

!!! tip "There is no back button"

    If something went wrong, close the dialog and start again. Nothing is saved until the last step.

## Step 1: Name

The name of your heating system, for example *Heating* or *House*. It is only a label.

![Step 1: the name of the heating system](assets/screenshots/setup-name.png){ .screenshot }

## Step 2: Heat source

Where does the heat come from? Choose the **meter** of your heating: an entity in Home Assistant that counts what the
heating uses or makes and only goes up.

![Step 2: the heat source, here a gas meter that counts energy input](assets/screenshots/setup-source.png){ .screenshot }

| Field | What to enter |
|---|---|
| **Name** | What you call the source, e.g. *Gas boiler*. Empty: the name of the meter. |
| **Reading** | The meter, e.g. your gas meter in m³ or kWh. If you already have a gas source in the Energy dashboard, it is preselected. |
| **The reading counts** | **Heat** or **energy input**, see below. |

**Heat or energy input?** This is the one question that needs a moment of thought:

![Energy input: gas, oil, pellets, the electricity of an immersion heater. Heat: a heat meter, the heat a heat pump reports.](assets/diagrams/heat-or-input.svg){ .diagram }

!!! tip "Heat pump"

    Most heat pumps report the heat they made, often called *heat energy*, *thermal energy* or *produced heat*.
    Choose that one, as **heat**. Its electricity would be the wrong meter: a heat pump makes 3 to 4 times as much
    heat as it uses electricity, and that ratio changes with the weather.

### No meter yet?

Heat Ledger needs one number that counts what your heating uses or makes. Three common ways to get one:

| Heating | How |
|---|---|
| **Boiler or heat pump with an integration** | Look at the entities of its integration first: many report gas consumption, energy or heat energy. That is the simplest meter there is. |
| **Gas boiler** | Read the gas meter: most have a magnet or a reflective mark on the last digit. A pulse sensor or an optical reader (ready-made, or built with ESPHome) counts it in m³. |
| **Oil burner** | [Fuel Ledger](https://benep.github.io/fuel_ledger/), the sister integration, works out the oil from the burner's run time, an on/off sensor or a smart plug in front of the boiler. Choose its **Heating oil Heat** as heat, without a factor. Or by hand: a template sensor that is 1 while the burner runs and 0 otherwise, an **Integral** helper over it, and the burner's output in kW as factor (only for a burner without modulation). |

Whichever you use, it must only go up, and it should show in the Energy dashboard as gas source too.

### Step 2b: Factor (only for energy input)

How many kWh of heat does one unit of your meter give? Typical values:

| Your meter counts | Factor | Why |
|---|---|---|
| Gas in m³ | about 9 to 10 | Calorific value × z-number (both on your gas bill) × efficiency of the boiler |
| Heating oil in litres | about 9 | A litre holds about 10 kWh, the boiler turns about 90 % of it into heat |
| Gas, oil or pellets in kWh | about 0.9 | The efficiency of the boiler |
| Burner run time in hours | the output of the burner in kW | Only for a burner that always runs at the same power |
| Electricity of an immersion heater | 1 | All of it becomes heat |

![Step 2b: the factor from the reading to heat](assets/screenshots/setup-factor.png){ .screenshot }

A factor that is a bit off is not a problem for the split: all rooms move up or down together, their shares stay the
same.

## Step 3: Pumps

The pumps tell Heat Ledger **when** heat flows to the rooms or into the hot water. Both fields are optional, but make
the split much more accurate.

![Which pump is which: circuit pump, hot water charging, and the circulation pump that does not count](assets/diagrams/pumps.svg){ .diagram }

![Step 3: the circuit pump and the hot water charging](assets/screenshots/setup-pumps.png){ .screenshot }

| Field | What to enter |
|---|---|
| **Circuit pump** | A binary sensor that is *on* while the pump for the radiators or the underfloor heating runs. |
| **Hot water charging** | A binary sensor that is *on* while the hot water tank is heated: its charging pump, or the hot water status of your boiler (also for a combi boiler). Not the circulation pump. |

### No binary sensor for a pump?

Many boilers report their pumps through their own integration. If yours does not, but the pump is plugged into a
smart plug or a switch that measures power (for example a Shelly), you can make one in a minute:

<div class="steps" markdown>

1. Go to **Settings → Devices & services → Helpers → Create helper → Threshold**.
2. Choose the **power** of the plug as entity and enter **5** as **upper limit** (a running pump uses more than
   5 W, a stopped one almost nothing).
3. Give it a name like *Circuit pump* and save. Use this new binary sensor in step 3.

</div>

![A Threshold helper on the power of the pump's plug](assets/screenshots/threshold-helper.png){ .screenshot }

You can add the pumps later as well: **Add heating circuit** for the circuit pump, the hot water under **Add
consumer**.

## Step 4: Room heating

Choose the **thermostats** of your radiators or underfloor heating. Each one becomes a *room heating* with its own
counter.

![Step 4: the thermostats, one per room](assets/screenshots/setup-thermostats.png){ .screenshot }

- Each room heating is named after its thermostat and goes into its area. Name it best for what it is (*Radiator*,
  *Underfloor heating*): Home Assistant shows the room through the area, as it does for lights.
- If a thermostat also reports its heating demand in % (Tado, for example), Heat Ledger uses that automatically.
- A room with two radiators and one thermostat counts as one room heating.

**Calculate the past days as well** (optional): tick this, and Heat Ledger works out the heat of every room for the
days Home Assistant still has recorded, 10 days by default. Your dashboards then do not start empty. It calculates
with the heating system as you have just set it up. This is written into the statistics once and cannot be undone
with a click, which is why it is not ticked by default. If you want to add more first (the sizes of the radiators,
say), leave it and choose **Calculate the past** in the gear of the heating system later, within a few days.

**Also estimate the time before, very roughly** (optional): goes back further, as far as Home Assistant has hourly
statistics of your heat source, often a year or more. Home Assistant does not keep the history of pumps and on/off
thermostats that long, so they count as always on there (unless a pump's power is measured, see
[More accurate](more-accurate.md#pumps-when-heat-flows)); each room gets the share it had in the recorded days,
adjusted by its hourly heating demand where a thermostat reports it in % (Tado, for example). Take the result as a
rough picture of the last winter, not as a bill: a room's month can easily be off by a quarter or more. It needs the
past days to be calibrated on, so it calculates those as well.

Click **Submit**. Home Assistant then asks for the **area** of each new device. Where the thermostat or the pump
already has one, it is filled in: just click **Finish**. The areas let the Energy dashboard group the rooms by floor.

## What you have now

Open **Settings → Devices & services → Heat Ledger**. You see your heating system with its parts:

![The integration page: the heating system with heat source, circuit, room heating and hot water](assets/screenshots/integration-page.png){ .screenshot }

| Part | What it is |
|---|---|
| **Heating system** | The whole thing. Its sensor **Unassigned heat** shows heat that waits to be shared out. |
| **Heat source** | Your meter. If it counts energy input, it gets a sensor **Heat produced** (the reading times the factor). |
| **Heating circuit** | Only if you chose a circuit pump: the radiators behind it, with a counter for all of them together. |
| **Room heating** | One per thermostat, with the counter **Heat** in kWh. |
| **Hot water** | Only if you chose the hot water charging, with the counter **Heat** in kWh. |

The counters start at 0 and grow from now on. If you ticked **Calculate the past days as well**, the Energy dashboard
shows the days before as well; the counters themselves still start at 0.

## Is it working?

Heat Ledger calculates every five minutes. This is how you see that everything is right:

- **After the first heating phase** (your meter counted something, and a thermostat is heating), the counter **Heat**
  of that room goes up. If your meter only reports a new value now and then, it takes that much longer.
- **After a day**, the rooms that heated have a value, and those switched off are at 0. Rooms and hot water together
  add up to about what your heat source counted since the setup.

If everything stays at 0, open the sensor **Unassigned heat** of the heating system:

| What you see | What it means |
|---|---|
| It stays at 0 as well | The heat source counted nothing since the setup. Check whether its meter goes up. |
| Its attribute **Blocked by** names an entity | That input is unavailable. The heat waits for as long as it is. |
| It goes up, but no room does | No thermostat asks for heat, or the circuit pump stands still. The heat waits until a room takes it. |

Continue with the [Energy dashboard](energy-dashboard.md).

## Adding and changing things later

On the integration page, the buttons at the top add more parts: **Add heat source** (a fireplace, an immersion
heater), **Add heating circuit**, and **Add consumer** (room heating or hot water). To change a part, click the gear
icon :material-cog: in its row. Its counter keeps its value.

![Adding a room heating, with "More accurate" opened](assets/screenshots/room-heating.png){ .screenshot }

What the fields under **More accurate** do is explained on [More accurate](more-accurate.md).
