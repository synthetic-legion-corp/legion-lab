# Legion Lab project: Warehouse AMR

Civilian warehouse autonomous-mobile-robot **algorithms in simulation only**, built on the shared Legion Lab core (`../../src/legion_lab/`).

**Civilian, simulation only.** Synthetic data only; passing these tests
does not prove any real system is safe or effective, and nothing here
can drive real hardware or run a real laboratory process.

## What it simulates
- Grid warehouse with shelves, pedestrian zones, and docks; deterministic A* routing that never crosses shelves.
- Pick-and-deliver tasks assigned to the nearest robot; payload over the simulated limit is refused, never carried.
- Pedestrian-stop and E-stop faults latch `SAFE_HOLD` via the core safety controller; an aborted run claims no task result.
- Battery drain with reserve/critical handling from the core mission machine; every robot ends docked or held.
- Seeded, replayable report with SHA-256 digest over report plus telemetry.

## Honest limits
- No real robot, warehouse, or fleet system; no throughput or safety-certification claim.
- No private Synthetic Legion core material; no interface that can drive real motors.

## Run it (from repository root)

```bash
PYTHONPATH=src:projects/warehouse-amr/src python3 -m warehouse_amr.cli --seed 42
PYTHONPATH=src:projects/warehouse-amr/src python3 -m unittest discover -s projects/warehouse-amr/tests -v
```

See `docs/DESIGN.md` and `docs/ALGORITHMS.md`.
