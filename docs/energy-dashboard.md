# Energy dashboard

The counters of Heat Ledger belong in the **gas** tab of the Energy dashboard. There, Home Assistant shows them as
individual devices: which room used how much heat, per day, week or month.

!!! info "Home Assistant 2026.12 or newer"

    Individual devices on the gas tab came with Home Assistant 2026.12. The tab is called *Gas* even if your heat
    comes from oil, wood or a heat pump; that does not matter.

## What it will look like

![The gas tab: heat per day, and its flow from gas boiler, solar thermal and wood stove through the floors to the rooms and the hot water](assets/screenshots/energy-dashboard.png){ .screenshot }

Home Assistant groups the rooms by **floor** and **area** by itself. Heat Ledger puts every room heating into the area
of its thermostat; give your areas a floor (**Settings → Areas, labels & zones**), and the grouping follows.

## Set it up

Go to **Settings → Dashboards → Energy** and open the tab **Gas**.

!!! warning "The gas source must count in kWh"

    Home Assistant only lets you combine gas sources and individual gas devices that count the same kind of unit:
    either all volume (m³) or all energy (kWh). The room counters count heat in kWh, so the **gas source must count in
    kWh** as well. If your gas meter counts m³, do not use it as gas source here: use the sensor **Heat produced** of
    Heat Ledger instead. It is your meter times the factor, in kWh.

![The gas section of the Energy settings, with the three sources and the individual devices](assets/screenshots/energy-gas-settings.png){ .screenshot }

<div class="steps" markdown>

1. **The source.** Under **Gas consumption**, click **Add gas source** and choose your heat source in kWh: the
   meter you gave Heat Ledger if it counts heat in kWh, otherwise Heat Ledger's sensor **Heat produced**. Remove a
   gas meter in m³ that is already there; what happens to its history is explained below. You can enter a price
   here as well, per kWh of heat (see below).
2. **The rooms.** Under **Individual gas devices**, click **Add device** and choose the **Heat** sensor of a room
   heating. Give it a **Display name** with the room, for example *Living room radiator*. Repeat for every room.
3. **The hot water.** Add its **Heat** sensor the same way.

</div>

!!! info "Your gas consumption so far disappears from the gas tab"

    If you remove a gas meter as source, the gas tab no longer shows what it counted so far: the dashboard only shows
    what is entered. Nothing is deleted. The statistics of the meter stay in Home Assistant, and you still see them in
    the history of the sensor. The gas tab then starts on the day you set up Heat Ledger.

!!! tip "The price is per kWh of heat"

    If **Heat produced** is your source, its price is for a kWh of **heat**, not for a kWh of gas or a litre of oil.
    Convert it: the **price of one unit of your meter divided by the factor** from the setup.

    | Your meter counts | Price per kWh of heat | Example |
    |---|---|---|
    | Gas in m³ or kWh | Gas price per kWh ÷ efficiency of the boiler | 0.12 ÷ 0.9 = 0.133 |
    | Heating oil in litres | Price per litre ÷ factor | 1.00 ÷ 9 = 0.111 |

    With the gas price from your bill and no conversion, the costs would be about 10 % too low. If your source
    already counts heat (a heat meter, district heating), enter its price per kWh as it is.

!!! tip "Display name"

    The charts show only one name per device, without its area: *Radiator* nine times does not help there. So the
    room goes into the display name, as for lights on the electricity tab. Without a display name, the dashboard
    shows the sensor's name, for example *Radiator Heat*.

**Untracked** is what your source counted beyond the room heating and the hot water: the fixed losses, if you entered
any, and the heat from before you set up Heat Ledger, unless you had the past days calculated.

## With a heating circuit

If you gave Heat Ledger a circuit pump, there is also a counter for the **heating circuit**: all its rooms together.

- **One circuit:** leave it out. Add the rooms directly as above; the dashboard then groups them by floor.
- **Several circuits** (radiators and underfloor heating, or one circuit per floor): add each circuit as a device,
  and each of its rooms with the circuit as **upstream device**. The rooms then sit below their circuit.

## A heat pump or an immersion heater

They show up twice: on the electricity tab as electricity, on the gas tab as heat. That is not counted twice, the
tabs are not added up. Set the price of the heat source on the gas tab to **0**, otherwise the costs appear twice in
the overview.

## Several heat sources

Add each source under **Gas consumption**. The first one is at the bottom of the bars: add solar thermal, wood or a
heat pump first and gas or oil last, just as the electricity tab puts the sun below the grid. The sources cannot be
reordered. If you remove one and add it again, it moves to the end; its history and costs so far stay, you only enter
its price again.

Home Assistant colours all gas sources in shades of the same red. A
[theme](https://www.home-assistant.io/integrations/frontend/#defining-themes) gives them colours of their own, one per
place in the list:

```yaml
frontend:
  themes:
    Heat sources:
      energy-gas-color-0: "#fdd835"  # solar thermal: yellow, unlike the orange of solar panels
      energy-gas-color-1: "#795548"  # wood: brown
      energy-gas-color-2: "#8e021b"  # gas: the red of Home Assistant
```

Then choose the theme in your profile. If you already use a theme, add the three lines to it. The colours apply to the
bars and the totals; in the gas flow all sources stay red.

## A heat dashboard

The electricity tab has charts per device; the gas tab does not have them yet. Heat Ledger brings two cards that
show them for the gas devices. With them you can build a dashboard of its own for your heat: everything of the gas
tab, plus your rooms over time and compared.

![A heat dashboard: heat per day, totals, the individual devices over time and compared, and the heat flow](assets/screenshots/heat-dashboard.png){ .screenshot }

You choose the period at the bottom, as in the Energy dashboard: from a day to a year. For a year, **Individual
devices detail usage** shows one bar per month, for today one per hour.

![Individual devices detail usage over this year: in winter the rooms are heated, in summer only the hot water is left](assets/screenshots/heat-devices-year.png){ .screenshot }

![Individual devices detail usage for today: the heat of every hour](assets/screenshots/heat-devices-today.png){ .screenshot }

The two cards show the rooms and the hot water you added to the gas tab of the Energy dashboard. As long as there
are none, they show all room heating and hot water of Heat Ledger by themselves. So this dashboard already works
before Home Assistant 2026.12, only without the heat flow, which came with that version.

<div class="steps" markdown>

1. Go to **Settings → Dashboards**, click **Add dashboard** and choose **New dashboard from scratch**.
2. Enter *Heat* as **Title**, choose an **Icon** such as `mdi:radiator` and click **Create**.
3. Open the new dashboard in the sidebar. Click the pencil (**Edit dashboard**), then the three dots and **Raw
   configuration editor**.
4. Replace everything there with the text below for your version of Home Assistant and click **Save**. Close the
   editor and click **Done**.

</div>

=== "Home Assistant 2026.12 or newer"

    ```yaml
    views:
      - title: Heat
        type: sections
        max_columns: 3
        dense_section_placement: true
        footer:
          card:
            type: energy-date-selection
            opening_direction: right
            vertical_opening_direction: up
        sections:
          - type: grid
            column_span: 3
            cards:
              - type: energy-compare
                grid_options:
                  columns: 36
              - type: energy-gas-graph
                title: Heat produced
                grid_options:
                  columns: 24
              - type: energy-sources-table
                title: Totals
                types:
                  - gas
                grid_options:
                  columns: 12
              - type: custom:heat-ledger-gas-devices-detail-graph
                title: Individual devices detail usage
                grid_options:
                  columns: 36
              - type: custom:heat-ledger-gas-devices-graph
                title: Individual devices total usage
                modes:
                  - pie
                  - bar
                grid_options:
                  columns: 36
              - type: gas-sankey
                title: Heat flow
                group_by_floor: true
                group_by_area: true
                grid_options:
                  columns: 36
    ```

=== "Before 2026.12"

    ```yaml
    views:
      - title: Heat
        type: sections
        max_columns: 3
        dense_section_placement: true
        footer:
          card:
            type: energy-date-selection
            opening_direction: right
            vertical_opening_direction: up
        sections:
          - type: grid
            column_span: 3
            cards:
              - type: energy-compare
                grid_options:
                  columns: 36
              - type: energy-gas-graph
                title: Heat produced
                grid_options:
                  columns: 24
              - type: energy-sources-table
                title: Totals
                types:
                  - gas
                grid_options:
                  columns: 12
              - type: custom:heat-ledger-gas-devices-detail-graph
                title: Individual devices detail usage
                grid_options:
                  columns: 36
              - type: custom:heat-ledger-gas-devices-graph
                title: Individual devices total usage
                modes:
                  - pie
                  - bar
                grid_options:
                  columns: 36
    ```

The bar at the bottom chooses the period, as on the Energy dashboard. You can also put the two cards on any other
dashboard: in the card picker they are called *Heat Ledger: gas devices over time* and *Heat Ledger: gas devices in
total*.

### Costs instead of kWh

If your heat source has a price on the gas tab (see [Set it up](#set-it-up)), both cards get a small switch in the
top right corner: **kWh** or your currency, for example **€**. On **€** they show what each room and the hot water
cost.

![The two individual device cards switched to costs: euros per day and per device](assets/screenshots/heat-dashboard-costs.png){ .screenshot }

A room costs its heat times the price of your heat source. The rooms therefore add up to the costs in the totals,
less the heat that no room took. If Home Assistant was off for a while, the totals lack the costs of the heat from
that time; the cards count them.

The switch applies to both cards, and your browser remembers it. Without a price there is no switch.

## Removing Heat Ledger

When you delete Heat Ledger or one of its room heatings, its sensors disappear, but their history stays. The Energy
dashboard keeps the entries and reports them as missing: remove them there by hand.
