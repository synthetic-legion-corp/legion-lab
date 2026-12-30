# Safety scope — Legion Lab

Legion Lab and its projects are **civilian and simulation only**. The
shared fail-safe core lives in `src/legion_lab/safety.py`; project
interlocks (for example in `projects/ag-ugv/`) build on it. Nothing here is a vehicle, a product,
or field-ready, and no code here can drive real motors or actuators.

## Fail-safe rules implemented and tested

1. Any fault, sensor dropout beyond threshold, geofence breach, no-go-zone
   entry, obstacle within stopping distance, or critical battery latches
   **SAFE_HOLD** (stop, hold position). Never continue on stale data.
2. Simulated E-stop latches SAFE_HOLD; releasing it **never auto-restarts**.
   Reset requires explicit acknowledgement, a named operator, and all
   inputs safe.
3. Simulated speed caps per UGV type; motion is disabled unless RUNNING
   with safe inputs and no latched E-stop.
4. Row loss trips SAFE_HOLD — never guess near crop.
5. Legion Weeder: uncertain classification or crop-margin violation lifts
   the simulated tool; crop hits are a test failure.
6. Legion Sprayer: simulated nozzle decisions only; no-spray buffers are
   absolute in simulation and merge-blocking in tests. No chemicals, rates,
   or deployment logic.
7. Legion Carrier: dispatch refused over the simulated load limit; battery
   reserve forces return/dock before critical.
8. Every scenario is seeded and replayable; same seed → identical digest.
9. Swarm OS: a mesh-partitioned node is quarantined — no new tasks or
   coordinator commands, only autonomous local return-to-dock. Healing
   clears quarantine, never a `SAFE_HOLD`. Out-of-order telemetry is
   rejected.

## Merge-blocking

A pull request that weakens or removes a safety test, interlock, or
fail-safe behavior is rejected unless the owner personally approves it with
a written rationale. Safety files are listed in `CODEOWNERS`.

## Beyond simulation

Any move to real hardware is a separate owner-gated step requiring risk
assessment, an independent hard safety layer, a named attestor, and
regulatory review where applicable. None of that is claimed or implied here.
