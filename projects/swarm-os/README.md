# Legion Lab project: Swarm OS (child simulation)

Civilian unmanned-ground-vehicle **swarm algorithms in simulation
only**, built on the shared Legion Lab core (`../../src/legion_lab/`).
In Synthetic Legion terms Legion OS is the parent system and Swarm OS
is the child edge/mesh system; this project is the public civilian
simulation of that child layer. The private parent core is not here.

What it simulates:

- **Nodes** — each wraps the core `SafetyController` (fail-safe
  `SAFE_HOLD`, E-stop latch, acknowledged named-operator reset) and
  `Mission` (phase state machine, battery reserve/critical).
- **Node telemetry** — deterministic frames (`swarm-node-telemetry/v1`);
  out-of-order/stale frames are rejected, never acted on.
- **Mesh + partition quarantine** — a node that cannot reach the
  coordinator is quarantined: no new tasks, no coordinator commands;
  its only allowed motion is autonomous local return-to-dock. Healing
  the link clears quarantine but never clears a `SAFE_HOLD`.
- **Task allocation** — greedy nearest-eligible, deterministic
  tie-breaking; quarantined/held/docked/low-battery nodes are refused
  and a task with no eligible node stays unassigned.
- **Return to dock** — every node ends docked or held; battery reserve
  forces return, critical battery trips `SAFE_HOLD`.
- **Deterministic replay** — same seed and inputs → identical report
  digest (SHA-256 over the report and full telemetry log).

## Honest limits

- **Simulation only.** Passing these tests does not prove any real
  vehicle or swarm is safe or effective anywhere.
- No hardware bought, connected, or tested; no field trials, no
  certification claim. Synthetic data only.
- Civilian work only (for example field-scouting waypoints). No
  payload, targeting, or deployment logic of any kind.
- No private Synthetic Legion core material; no interface that can
  drive real motors or actuators.

## Run it (from repository root)

```bash
PYTHONPATH=src:projects/swarm-os/src python3 -m swarm_os.cli --seed 42
PYTHONPATH=src:projects/swarm-os/src python3 -m swarm_os.cli --seed 42 --fault partition
PYTHONPATH=src:projects/swarm-os/src python3 -m unittest discover -s projects/swarm-os/tests -v
```

See `docs/DESIGN.md` and `docs/ALGORITHMS.md`.
