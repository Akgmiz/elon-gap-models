# Loop capacity

How many people per hour per direction can a single-bore car tunnel carry, and
what would it take for one to match a bus lane, a tram or a metro?

The Boring Company publishes no ridership and no throughput figure for the Las
Vegas Loop. A new tunnel was finished on 12 December 2026 with no opening date and
no capacity number. So this script does the arithmetic from stated assumptions.

## Run it

```
python3 loop_capacity.py
```

Python 3.6 or newer, standard library only, nothing to install. Edit `PARAMETERS`
or `SCENARIOS` at the top of the file to ask a different question. Every printed
number is computed from those values.

## Assumptions

The Boring Company publishes none of these, so they are planning assumptions, not
measurements. They are set to be kind to the Loop.

| Parameter | Value | Reasoning | How wrong it could be |
| --- | --- | --- | --- |
| `dwell_seconds` | 30 | A car has to stop, be boarded, be closed and leave | 20 with staff loading, 45 in practice at a busy station |
| `headway_seconds` | 2 | Cars 2 seconds apart at 60 km/h is a 33 m gap | This is the generous end. A car tunnel has no signalling system and human or assisted drivers |
| `speed_kmh` | 60 | Loop runs short hops between stations | Not used in the capacity arithmetic, only for trip time |
| `station_spacing_km` | 1.5 | Typical for a downtown loop | Affects trip time, not capacity |

Reference throughputs for other modes are order-of-magnitude figures from transit
planning practice, not measurements of any specific line: a bus lane around 3,600
people per hour per direction, light rail around 12,000, a metro around 40,000.

## Output

From a run on 18 December 2026:

```
plausible configurations
configuration                       cars/hour    pphpd  limited by
one bay, three passengers                 120      360     station
one bay, full car                         120      480     station
two bays, three passengers                240      720     station
two bays, full car                        240      960     station
four bays, full car                       480     1920     station
```

The station binds in every case, not the tunnel. That is the finding.

```
what it would take to match a bus lane, a tram or a metro, at 4 passengers per car
reference                                              pphpd  cars/h  headway   bays
bus lane, 60 buses an hour with 60 seats each          3,600     900     4.0s    7.5
light rail, two-car train every 5 minutes             12,000    3000     1.2s   25.0
metro, six-car train every 2 minutes                  40,000   10000     0.4s   83.3
```

Matching a bus lane needs 7.5 loading bays. Matching a tram needs a car every 1.2
seconds and 25 bays. Matching a metro needs a car every 0.4 seconds and 83 bays.

```
the tunnel alone, at 3.5 passengers per car
   1.0s headway:  3600 cars/hour,  12600 pphpd
   2.0s headway:  1800 cars/hour,   6300 pphpd
   3.0s headway:  1200 cars/hour,   4200 pphpd
```

The tunnel itself could in principle move several thousand people an hour. The
loading bay is what stops it.

## What it does not model

- Merging at junctions, where several station streams join one bore.
- Vehicle turnaround and parking between trips.
- Station circulation: stairs, lifts and escalators move people far slower than a
  car can arrive.
- Safety headway at speed with no signalling system.
- Mixed use, freight or utility traffic sharing the bore.

Each of those makes the real number lower, not higher.

## What would falsify it

Boring Company's actual hourly ridership for the Las Vegas Convention Center
loop. That number exists internally and has never been published. It is the single
cheapest thing that would settle this, and it would take one line on their site.
