# Starmind thermal and mass budget

A one-file model of what it takes to run a given amount of compute in low Earth
orbit: radiator area, solar array area, battery, and the tonnes that have to be
launched.

SpaceX has an FCC order for an orbital data centre constellation and Starlink's
own updates page describes up to a million AI satellites. No hardware is in
orbit. This script asks the only question a person without a launch vehicle can
ask: does the mass budget close?

## Run it

```
python3 thermal_budget.py
```

Python 3.6 or newer, standard library only, no installation. To ask a different
question, edit `PARAMETERS` or `SCENARIOS` at the top of the file. Every number in
the output is computed from those values; nothing is typed in as a result.

## Assumptions, and where each comes from

| Parameter | Value | Where it comes from | How wrong it could be |
| --- | --- | --- | --- |
| `solar_constant_w_m2` | 1361 | Standard solar irradiance at 1 AU | Not wrong, this one is physics |
| `cell_efficiency` | 0.30 | Space-qualified triple-junction cells | 0.28 to 0.32 today |
| `array_packing_factor` | 0.85 | Cell area to full array area, allowing for gaps, hinges, wiring | Could be 0.8 |
| `array_degradation` | 0.80 | End of life after 5 to 7 years of radiation | Could be 0.7 for a long-lived satellite |
| `array_kg_m2` | 2.5 | Roll-out arrays with structure and harness | 2 to 4 |
| `radiator_emissivity` | 0.9 | White paint or optical solar reflector | 0.85 to 0.92 |
| `radiator_temp_k` | 320 | 47 C coolant, comfortable for dense electronics | Swept from 290 to 360 K in the output |
| `earth_sink_temp_k` | 230 | Effective sink for a radiator face pointed at Earth | 220 to 250 |
| `radiator_kg_m2` | 8.0 | Panels, heat pipes, coolant, fittings | 5 to 12; this is the softest number here |
| `overhead_fraction` | 0.15 | Pumps, comms, avionics, as a fraction of compute | 0.1 to 0.25 |
| `battery_wh_kg` | 150 | Pack-level lithium ion | 130 to 180 |
| `orbit_minutes`, `eclipse_minutes` | 95, 35 | Typical low Earth orbit | Eclipse varies with altitude and season |
| `structure_fraction` | 0.15 | Bus structure and mechanisms, as a fraction of the above | 0.1 to 0.2 |
| `starship_payload_t` | 100 | SpaceX's published reusable payload to low Earth orbit | Published figure, not measured by us |

## Output

From a run on 18 December 2026:

```
what one satellite needs, by compute load
 compute  electric   radiator      solar   battery     mass   kg/kW  launches
     1kW        1kW         1m2         4m2        4kg     0.0t      28      0.00
    10kW       12kW        12m2        41m2       45kg     0.3t      28      0.00
    50kW       57kW        62m2       207m2      224kg     1.4t      28      0.01
   100kW      115kW       124m2       414m2      447kg     2.8t      28      0.03
  1000kW     1150kW      1240m2      4142m2     4472kg    28.5t      28      0.28
```

Read the last two columns. A megawatt of compute in orbit is about 28 tonnes of
hardware and a third of a Starship load, before any redundancy.

```
where the mass goes, at the largest scenario
  radiator_kg            9920 kg   34.9%
  solar_kg              10355 kg   36.4%
  battery_kg             4472 kg   15.7%
  structure_kg           3712 kg   13.0%
```

Heat rejection is a third of the satellite. It is not an afterthought bolted onto
a computer.

```
scaling to a constellation, at 100 kW of compute per satellite
  satellites         mass_t   radiator_km2  starship_launches
       1,000          2,846            0.1                 28
      10,000         28,459            1.2                285
   1,000,000      2,845,910          124.0             28,459
```

A million satellites at 100 kW each is about 2.8 million tonnes and 28,459
Starship flights. At one flight a day that is 78 years of launches, for the
hardware alone.

## What it does not model, and where it is too kind

- It assumes a two-sided radiator with deep space on one side. In a dense
  constellation satellites radiate at each other, which makes every number here
  worse.
- It ignores direct sunlight on the radiator and Earth infrared on the
  space-facing side.
- It ignores radiation hardness, which lowers the useful watts per kilogram of
  compute.
- It assumes the compute itself is massless, which it is not: a 100 kW server
  rack in space has its own mass on top of the power and thermal plant modelled
  here. That makes the real number larger, not smaller.
- It treats launch mass as the only constraint. Assembly, servicing, orbital
  debris and spectrum are not in the model.

## What would falsify it

Published radiator performance from a real orbital compute demonstration, or a
sustained Starship cadence above 100 flights a year, which is the only thing that
turns 28,459 launches into a decade rather than a century. Either would change the
conclusion. Neither exists yet.
