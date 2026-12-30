# Legion Lab project: Ag-UGV

Agricultural unmanned ground vehicle (UGV) **algorithms in simulation
only**, built on the shared Legion Lab core (`../../src/legion_lab/`).

Six named UGV types share the core safety/mission/simulation layer plus a
deterministic field simulator, row following, and coverage planning:

| Priority | UGV | Work |
|---|---|---|
| 1 | **Legion Scout** | Scouting/monitoring, crop-health and weed-hotspot mapping |
| 2 | **Legion Weeder** | Mechanical weeding with crop-avoidance margins |
| 3 | **Legion Seeder** | Precision seeding spacing/depth control logic |
| 4 | **Legion Sampler** | Soil sampling, digest-pinned chain of custody |
| 5 | **Legion Sprayer** | Precision-treatment targeting — simulation only, gated |
| 6 | **Legion Carrier** | Harvest transport/logistics, routing and load limits |

## Honest limits

- **Simulation only.** Passing these tests does not prove a real vehicle
  is safe or effective in a real field.
- No hardware bought, connected, or tested; no field trials, no
  yield/agronomy claims, no certification claim.
- Synthetic data only.
- Legion Sprayer contains simulated nozzle on/off decisions on synthetic
  data only — no chemicals, no application rates, no deployment logic.
- No private Synthetic Legion core material; no interface that can drive
  real motors or actuators.

## Run it (from repository root)

```bash
PYTHONPATH=src:projects/ag-ugv/src python3 -m ag_ugv.cli legion-scout --seed 42
PYTHONPATH=src:projects/ag-ugv/src python3 -m unittest discover -s projects/ag-ugv/tests -v
```

Same seed → identical report digest (deterministic, replayable).
See `docs/UGV_TYPES.md` and `docs/ALGORITHMS.md`.
