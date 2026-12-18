#!/usr/bin/env python3
"""Orbital data centre mass and area budget.

Answers one question: what does it take to put a given amount of compute in low
Earth orbit, in square metres of radiator, square metres of solar array, and
tonnes of hardware?

Everything the script prints is computed from PARAMETERS below. Change a number
there and the tables change. No third-party packages, Python 3.6 or newer.

The scenario table at the bottom of the output is the one to read first.
"""

# ---------------------------------------------------------------------------
# PARAMETERS. Every number here is an assumption; the README says where each
# one comes from and how much it could be wrong by.
# ---------------------------------------------------------------------------

PARAMETERS = {
    # Environment
    "solar_constant_w_m2": 1361.0,      # W/m2 at 1 AU, standard value
    "earth_ir_w_m2": 230.0,             # W/m2, typical low Earth orbit
    "albedo": 0.30,                     # fraction of sunlight reflected by Earth

    # Solar array
    "cell_efficiency": 0.30,            # space-qualified triple junction class
    "array_packing_factor": 0.85,       # cell area to array area, gaps and wiring
    "array_degradation": 0.80,          # end of life fraction of beginning of life
    "array_kg_m2": 2.5,                 # roll-out array with structure and harness

    # Radiator
    "radiator_emissivity": 0.9,         # white paint or OSR class coating
    "radiator_temp_k": 320.0,           # 47 C coolant, comfortable for dense electronics
    "deep_space_temp_k": 4.0,           # cosmic background
    "earth_sink_temp_k": 230.0,         # effective sink for a face pointed at Earth
    "radiator_kg_m2": 8.0,              # panels, heat pipes, coolant, fittings

    # Power system
    "overhead_fraction": 0.15,          # pumps, comms, avionics, as a fraction of compute
    "battery_wh_kg": 150.0,             # pack level lithium ion
    "orbit_minutes": 95.0,
    "eclipse_minutes": 35.0,
    "structure_fraction": 0.15,         # bus structure and mechanisms, fraction of the above

    # Launch
    "starship_payload_t": 100.0,        # SpaceX published reusable payload to LEO
}

# Compute loads to size, in kW. Edit this list to ask different questions.
SCENARIOS = [1, 10, 50, 100, 1000]

# Radiator temperatures to sweep, in kelvin.
TEMPERATURE_SWEEP = [290, 300, 310, 320, 340, 360]

SIGMA = 5.670374419e-8  # Stefan-Boltzmann constant, W/(m^2 K^4)


def solar_w_m2(p):
    """End-of-life electrical watts per square metre of array."""
    return p["solar_constant_w_m2"] * p["cell_efficiency"] * p["array_packing_factor"] * p["array_degradation"]


def radiator_w_m2(p, temp_k=None):
    """Heat a two-sided radiator sheds per square metre at the given coolant temperature."""
    temp = p["radiator_temp_k"] if temp_k is None else temp_k
    space_side = p["radiator_emissivity"] * SIGMA * (temp ** 4 - p["deep_space_temp_k"] ** 4)
    earth_side = p["radiator_emissivity"] * SIGMA * (temp ** 4 - p["earth_sink_temp_k"] ** 4)
    return space_side + earth_side


def budget(compute_kw, p):
    """Everything needed for compute_kw of compute, in orbit."""
    compute_w = compute_kw * 1000.0
    electrical_w = compute_w * (1.0 + p["overhead_fraction"])
    waste_w = electrical_w  # steady state: every watt in leaves as heat

    radiator_m2 = waste_w / radiator_w_m2(p)
    solar_m2 = electrical_w / solar_w_m2(p)
    eclipse_hours = p["eclipse_minutes"] / 60.0
    battery_kg = electrical_w * eclipse_hours / p["battery_wh_kg"]

    radiator_kg = radiator_m2 * p["radiator_kg_m2"]
    solar_kg = solar_m2 * p["array_kg_m2"]
    structure_kg = p["structure_fraction"] * (radiator_kg + solar_kg + battery_kg)
    total_kg = radiator_kg + solar_kg + battery_kg + structure_kg

    return {
        "compute_kw": compute_kw,
        "electrical_kw": electrical_w / 1000.0,
        "radiator_m2": radiator_m2,
        "solar_m2": solar_m2,
        "battery_kg": battery_kg,
        "radiator_kg": radiator_kg,
        "solar_kg": solar_kg,
        "structure_kg": structure_kg,
        "mass_t": total_kg / 1000.0,
        "kg_per_kw": total_kg / compute_kw,
        "launches": total_kg / (p["starship_payload_t"] * 1000.0),
    }


def print_parameters(p):
    print("parameters (edit PARAMETERS at the top of this file)")
    for key in sorted(p):
        print(f"  {key:28s} {p[key]}")
    print(f"  {'solar_w_m2_eol':28s} {solar_w_m2(p):.1f}  (computed)")
    print(f"  {'radiator_w_m2':28s} {radiator_w_m2(p):.1f}  (computed)")


def print_budget_table(p):
    print()
    print("what one satellite needs, by compute load")
    header = f"{'compute':>8} {'electric':>9} {'radiator':>10} {'solar':>10} {'battery':>9} {'mass':>8} {'kg/kW':>7} {'launches':>9}"
    print(header)
    for kw in SCENARIOS:
        b = budget(kw, p)
        print(f"{b['compute_kw']:>6.0f}kW {b['electrical_kw']:>8.0f}kW {b['radiator_m2']:>9.0f}m2 "
              f"{b['solar_m2']:>9.0f}m2 {b['battery_kg']:>8.0f}kg {b['mass_t']:>7.1f}t "
              f"{b['kg_per_kw']:>7.0f} {b['launches']:>9.2f}")


def print_mass_split(p):
    print()
    print("where the mass goes, at the largest scenario")
    b = budget(SCENARIOS[-1], p)
    for name in ("radiator_kg", "solar_kg", "battery_kg", "structure_kg"):
        share = 100.0 * b[name] / (b["mass_t"] * 1000.0)
        print(f"  {name:16s} {b[name]:>10.0f} kg  {share:>5.1f}%")


def print_temperature_sweep(p):
    print()
    print("sensitivity: coolant temperature against radiator area and mass, per MW")
    print(f"{'temp_k':>8} {'radiator_m2':>12} {'mass_t':>9} {'kg/kW':>7}")
    saved = p["radiator_temp_k"]
    for temp in TEMPERATURE_SWEEP:
        p["radiator_temp_k"] = temp
        b = budget(1000.0, p)
        print(f"{temp:>8.0f} {b['radiator_m2']:>11.0f}m2 {b['mass_t']:>8.1f}t {b['kg_per_kw']:>7.0f}")
    p["radiator_temp_k"] = saved


def print_constellation(p):
    print()
    print("scaling to a constellation, at 100 kW of compute per satellite")
    print(f"{'satellites':>12} {'mass_t':>14} {'radiator_km2':>14} {'starship_launches':>18}")
    per_sat = budget(100.0, p)
    for count in (1000, 10000, 1000000):
        mass_t = per_sat["mass_t"] * count
        radiator_km2 = per_sat["radiator_m2"] * count / 1e6
        launches = mass_t / p["starship_payload_t"]
        print(f"{count:>12,} {mass_t:>14,.0f} {radiator_km2:>14,.1f} {launches:>18,.0f}")


def main():
    p = dict(PARAMETERS)
    print_parameters(p)
    print_budget_table(p)
    print_mass_split(p)
    print_temperature_sweep(p)
    print_constellation(p)


if __name__ == "__main__":
    main()
