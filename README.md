**Silent Failures**  
by Anuj Gupta

# Two models for two things that cannot be built

Two small Python scripts that do the arithmetic on two claims usually argued
about rather than counted. Each one prints its own tables, and every number in
them is computed from the parameters at the top of the file.

## Orbital compute: thermal and mass budget

`thermal_budget.py` sizes what it takes to run a given amount of compute in low
Earth orbit: radiator area, solar array area, battery, and the tonnes that have
to be launched.

The conclusion: orbital compute is mass-limited. Heat rejection and power
generation, not the computers, are what you launch, and at constellation scale
it becomes a launch-cadence problem rather than a silicon one.

Assumptions, sources and what would falsify it: [thermal_budget.md](thermal_budget.md)

## The Loop: station capacity

`loop_capacity.py` works out how many people per hour per direction a
single-bore car tunnel can carry, and what it would take for one to match a bus
lane, a tram or a metro.

The conclusion: the Loop is station-limited. Loading bays, not tunnel headway,
set the ceiling, so the tunnel has spare capacity the stations cannot use.

Assumptions, sources and what would falsify it: [loop_capacity.md](loop_capacity.md)

## Run them

```
python3 thermal_budget.py
python3 loop_capacity.py
```

Python 3.6 or newer, standard library only, nothing to install. Each script
prints its tables; edit `PARAMETERS` or `SCENARIOS` at the top of a file to ask
a different question. The `.md` file beside each script says where every
assumption came from, how far wrong it could be, and what would falsify the
result.

## Licence

MIT. See [LICENSE](LICENSE).
