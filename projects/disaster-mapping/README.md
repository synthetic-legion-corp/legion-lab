# Legion Lab project: Disaster Mapping

Civilian disaster-area **mapping algorithms in simulation only** — a ground robot builds a map of a synthetic affected area for civilian responders, on the shared Legion Lab core.

**Civilian, simulation only.** Synthetic data only; passing these tests
does not prove any real system is safe or effective, and nothing here
can drive real hardware or run a real laboratory process.

## What it simulates
- Frontier exploration over a synthetic grid with rubble and hazard cells; hazard cells are mapped, never entered.
- Stale or out-of-order sensor frames are rejected; simulated sensor dropout latches `SAFE_HOLD` instead of guessing.
- Coverage percentage and hazard locations are reported with a digest-pinned, replayable map.
- Battery reserve stops exploration before critical charge.

## Honest limits
- No real robot, sensor, or emergency deployment; no rescue-effectiveness claim.
- Synthetic grids only — not a model of any real disaster site.

## Run it (from repository root)

```bash
PYTHONPATH=src:projects/disaster-mapping/src python3 -m disaster_mapping.cli --seed 42
PYTHONPATH=src:projects/disaster-mapping/src python3 -m unittest discover -s projects/disaster-mapping/tests -v
```

See `docs/DESIGN.md` and `docs/ALGORITHMS.md`.
