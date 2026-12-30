![Synthetic Legion](assets/synthetic-legion-logo.png)

# Legion Lab (open-core) v0.1

Public **civilian** open-core from Synthetic Legion Corp (owner:
Alexander Padalka). Legion Lab is the shared simulation core — fail-safe
safety controller, mission state machine, and deterministic, digest-pinned
simulation helpers — plus civilian projects built on it.

**Simulation only.** Nothing here can drive real motors or actuators, and
passing these tests does not prove any real vehicle is safe or effective.

## Layout

- `src/legion_lab/` — shared core: `safety` (fail-safe `SAFE_HOLD`,
  E-stop latch, acknowledged reset), `mission` (phase state machine,
  battery reserve/critical), `sim` (deterministic report digests),
  `errors`.
- `projects/ag-ugv/` — first project: agricultural UGV algorithms with
  six named types (Legion Scout, Legion Weeder, Legion Seeder,
  Legion Sampler, Legion Sprayer, Legion Carrier). See its
  [README](projects/ag-ugv/README.md).
- `projects/swarm-os/` — Swarm OS child simulation: civilian UGV swarm
  nodes on the shared core — telemetry, mesh partition quarantine,
  deterministic task allocation, return-to-dock, replay digest. See
  its [README](projects/swarm-os/README.md).
- `projects/warehouse-amr/` — warehouse AMR pick-and-deliver, payload limits, pedestrian stop. See its [README](projects/warehouse-amr/README.md).
- `projects/disaster-mapping/` — civilian disaster-area frontier mapping, hazard cells never entered. See its [README](projects/disaster-mapping/README.md).
- `projects/infrastructure-inspection/` — bridge/pipeline/tower/dam inspection, standoff and wind limits. See its [README](projects/infrastructure-inspection/README.md).
- `projects/civilian-drones/` — mapping/inspection/agriculture-scouting drone flights, altitude cap, no-fly zones, return-to-home. See its [README](projects/civilian-drones/README.md).
- `tests/` — core tests. Each project carries its own tests.

Six civilian projects now sit on the shared core: agricultural UGV,
Swarm OS, warehouse AMR, disaster mapping, infrastructure inspection,
and civilian drones — each simulation only, each added by owner
approval. This packet contains no private Synthetic Legion core
material.

## Honest limits

- No hardware bought, connected, or tested; no field trials.
- No yield, agronomy, safety-certification, or deployment claims.
- Synthetic data only; seeded scenarios are replayable
  (same seed → identical digest).

## Run it

```bash
PYTHONPATH=src:projects/ag-ugv/src python3 -m ag_ugv.cli legion-scout --seed 42
PYTHONPATH=src:projects/swarm-os/src python3 -m swarm_os.cli --seed 42
PYTHONPATH=src:projects/ag-ugv/src:projects/swarm-os/src python3 -m unittest discover -s tests -v
PYTHONPATH=src:projects/ag-ugv/src:projects/swarm-os/src python3 -m unittest discover -s projects/ag-ugv/tests -v
PYTHONPATH=src:projects/ag-ugv/src:projects/swarm-os/src python3 -m unittest discover -s projects/swarm-os/tests -v
PYTHONPATH=src:projects/ag-ugv/src:projects/swarm-os/src:projects/warehouse-amr/src:projects/disaster-mapping/src:projects/infrastructure-inspection/src:projects/civilian-drones/src python3 -m unittest discover -s projects/warehouse-amr/tests -v
PYTHONPATH=src:projects/ag-ugv/src:projects/swarm-os/src:projects/warehouse-amr/src:projects/disaster-mapping/src:projects/infrastructure-inspection/src:projects/civilian-drones/src python3 -m unittest discover -s projects/disaster-mapping/tests -v
PYTHONPATH=src:projects/ag-ugv/src:projects/swarm-os/src:projects/warehouse-amr/src:projects/disaster-mapping/src:projects/infrastructure-inspection/src:projects/civilian-drones/src python3 -m unittest discover -s projects/infrastructure-inspection/tests -v
PYTHONPATH=src:projects/ag-ugv/src:projects/swarm-os/src:projects/warehouse-amr/src:projects/disaster-mapping/src:projects/infrastructure-inspection/src:projects/civilian-drones/src python3 -m unittest discover -s projects/civilian-drones/tests -v
```

## Contributing

Fork → branch in your fork → pull request → CI → review → owner approval.
See [CONTRIBUTING.md](CONTRIBUTING.md), [SAFETY.md](SAFETY.md), and
[GOVERNANCE.md](GOVERNANCE.md).

## License

Licensed under the Apache License, Version 2.0 (approved by Alexander on
2026-12-30) — see [LICENSE](LICENSE) and [NOTICE](NOTICE). Copyright 2026
Alexander Padalka / Synthetic Legion Corp. See [PATENTS.md](PATENTS.md)
for the careful patent notice.
