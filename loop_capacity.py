#!/usr/bin/env python3
"""Loop capacity model.

How many people per hour per direction can a single-bore car tunnel carry?

The Boring Company publishes no ridership or throughput figures for the Las Vegas
Loop, so this is arithmetic from stated assumptions rather than a measurement.
Every number printed is computed from PARAMETERS and SCENARIOS below.

Python 3.6 or newer, standard library only.
"""

# ---------------------------------------------------------------------------
# PARAMETERS. The Boring Company publishes none of these for the Loop, so they
# are planning assumptions. The README explains each one.
# ---------------------------------------------------------------------------

PARAMETERS = {
    "dwell_seconds": 30.0,        # time one car occupies a loading bay
    "headway_seconds": 2.0,       # minimum gap between cars in the running tunnel
    "speed_kmh": 60.0,            # running speed
    "station_spacing_km": 1.5,    # average distance between stations
}

# Reference throughputs from transit planning practice, passengers per hour per
# direction. Order of magnitude only, not measurements of a specific line.
REFERENCE = [
    ("bus lane, 60 buses an hour with 60 seats each", 3600),
    ("light rail, two-car train every 5 minutes", 12000),
    ("metro, six-car train every 2 minutes", 40000),
]

# Configurations to evaluate: label, loading bays, passengers per car.
SCENARIOS = [
    ("one bay, three passengers", 1, 3.0),
    ("one bay, full car", 1, 4.0),
    ("two bays, three passengers", 2, 3.0),
    ("two bays, full car", 2, 4.0),
    ("four bays, full car", 4, 4.0),
]

OCCUPANCY_SWEEP = [2.0, 3.0, 3.5, 4.0]
BAY_SWEEP = [1, 2, 3, 4]
HEADWAY_SWEEP = [1.0, 2.0, 3.0, 5.0, 10.0]


def capacity(occupancy, bays, p):
    """Passengers per hour per direction, and which constraint binds."""
    station_limit = 3600.0 / p["dwell_seconds"] * bays  # cars the station can load per hour
    tunnel_limit = 3600.0 / p["headway_seconds"]        # cars the tunnel can keep apart
    cars_per_hour = min(station_limit, tunnel_limit)
    limiter = "station" if station_limit <= tunnel_limit else "tunnel"
    return {
        "pphpd": cars_per_hour * occupancy,
        "cars_per_hour": cars_per_hour,
        "station_limit": station_limit,
        "tunnel_limit": tunnel_limit,
        "limiter": limiter,
    }


def print_parameters(p):
    print("parameters (edit PARAMETERS at the top of this file)")
    for key in sorted(p):
        print(f"  {key:22s} {p[key]}")
    trip_seconds = p["station_spacing_km"] / p["speed_kmh"] * 3600.0
    print(f"  {'trip_between_stations':22s} {trip_seconds:.0f} s  (computed)")


def print_scenarios(p):
    print()
    print("plausible configurations")
    print(f"{'configuration':34s} {'cars/hour':>10} {'pphpd':>8} {'limited by':>11}")
    for label, bays, occupancy in SCENARIOS:
        c = capacity(occupancy, bays, p)
        print(f"{label:34s} {c['cars_per_hour']:>10.0f} {c['pphpd']:>8.0f} {c['limiter']:>11s}")


def print_grid(p):
    print()
    print("passengers per hour per direction, by bays and car occupancy")
    header = f"{'occupancy':>9} |" + "".join(f" {b:>7} bay" for b in BAY_SWEEP)
    print(header)
    for occupancy in OCCUPANCY_SWEEP:
        row = f"{occupancy:>9.1f} |"
        for bays in BAY_SWEEP:
            row += f" {capacity(occupancy, bays, p)['pphpd']:>10.0f}"
        print(row)


def print_limits(p):
    print()
    print("which constraint binds, at 3.5 passengers per car")
    for bays in BAY_SWEEP:
        c = capacity(3.5, bays, p)
        print(f"  {bays} bay(s): station allows {c['station_limit']:>5.0f} cars/hour, "
              f"tunnel allows {c['tunnel_limit']:>5.0f}, so {c['limiter']} binds")


def print_reference_gap(p):
    print()
    print("what it would take to match a bus lane, a tram or a metro, at 4 passengers per car")
    print(f"{'reference':52s} {'pphpd':>7} {'cars/h':>7} {'headway':>8} {'bays':>6}")
    for label, target in REFERENCE:
        cars_per_hour = target / 4.0
        headway = 3600.0 / cars_per_hour
        bays = cars_per_hour * p["dwell_seconds"] / 3600.0
        print(f"{label:52s} {target:>7,} {cars_per_hour:>7.0f} {headway:>7.1f}s {bays:>6.1f}")


def print_tunnel_floor(p):
    print()
    print("the tunnel alone, at 3.5 passengers per car")
    for headway in HEADWAY_SWEEP:
        cars = 3600.0 / headway
        print(f"  {headway:>4.1f}s headway: {cars:>5.0f} cars/hour, {cars * 3.5:>6.0f} pphpd")


def main():
    p = dict(PARAMETERS)
    print_parameters(p)
    print_scenarios(p)
    print_grid(p)
    print_limits(p)
    print_reference_gap(p)
    print_tunnel_floor(p)


if __name__ == "__main__":
    main()
