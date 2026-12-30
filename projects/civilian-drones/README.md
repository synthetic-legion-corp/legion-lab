# Legion Lab project: Civilian Drones

Civilian drone **flight algorithms in simulation only** — mapping, inspection, and agriculture scouting — on the shared Legion Lab core.

**Civilian, simulation only.** Synthetic data only; passing these tests
does not prove any real system is safe or effective, and nothing here
can drive real hardware or run a real laboratory process.

## What it simulates
- Purpose allowlist: mapping, inspection, agriculture scouting only; anything else is refused.
- Altitude cap and no-fly zones are checked before takeoff; offending waypoints are refused, never flown.
- Wind limit, geofence breach, and E-stop latch `SAFE_HOLD`; lost link and battery reserve trigger return-to-home and landing.
- Camera-payload scouting model only; seeded, digest-pinned flight report.

## Honest limits
- No real aircraft, airspace authorization, or flight claim; simulated limits are design targets, not regulations.
- No payload delivery or deployment logic of any kind.

## Run it (from repository root)

```bash
PYTHONPATH=src:projects/civilian-drones/src python3 -m civilian_drones.cli --seed 42
PYTHONPATH=src:projects/civilian-drones/src python3 -m unittest discover -s projects/civilian-drones/tests -v
```

See `docs/DESIGN.md` and `docs/ALGORITHMS.md`.
