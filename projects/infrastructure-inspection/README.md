# Legion Lab project: Infrastructure Inspection

Civilian infrastructure **inspection algorithms in simulation only** (bridge, pipeline, tower, dam), on the shared Legion Lab core.

**Civilian, simulation only.** Synthetic data only; passing these tests
does not prove any real system is safe or effective, and nothing here
can drive real hardware or run a real laboratory process.

## What it simulates
- Nearest-neighbour inspection route over synthetic assets with deterministic tie-breaking.
- Minimum standoff distance enforced before departure and at every asset; closer approaches are refused.
- Synthetic defect scoring with seeded noise; assets at or above the flag threshold are reported for human review.
- Wind limit, geofence breach, and E-stop latch `SAFE_HOLD`; an aborted run claims no inspection result.

## Honest limits
- No real robot, sensor, or structure; defect scores are synthetic, not structural assessments.
- Flagging is a prompt for qualified human inspection, never a safety verdict.

## Run it (from repository root)

```bash
PYTHONPATH=src:projects/infrastructure-inspection/src python3 -m infrastructure_inspection.cli --seed 42
PYTHONPATH=src:projects/infrastructure-inspection/src python3 -m unittest discover -s projects/infrastructure-inspection/tests -v
```

See `docs/DESIGN.md` and `docs/ALGORITHMS.md`.
