# Swarm OS child simulation — design

Parent/child model: Legion Lab is the public civilian core (safety,
mission, deterministic simulation). Swarm OS is a child project on that
core, simulating the edge/mesh layer of a civilian UGV swarm. It
imports the parent core; it does not copy or replace it, and it
contains no private Synthetic Legion material.

## Pieces

| Module | Role |
|---|---|
| `node.py` | Simulated node: core safety + mission, telemetry frames, motion, return-to-dock |
| `mesh.py` | Radio-range links, coordinator reachability, partition quarantine/heal |
| `allocation.py` | Deterministic nearest-eligible task allocation |
| `sim.py` | End-to-end seeded mission, fault injection, digest-pinned report |
| `cli.py` | Command-line demo |

## Safety rules (merge-blocking in tests)

1. Any E-stop latches fleet `SAFE_HOLD`; releasing it never
   auto-restarts. Reset needs acknowledgement + named operator + safe
   inputs (core rule, unchanged).
2. A partitioned node is quarantined: refused new tasks and
   coordinator commands; only autonomous local return-to-dock is
   allowed. It never guesses or continues work on stale data.
3. Healing a partition clears quarantine only — never a `SAFE_HOLD`.
4. Battery reserve (20%) makes a node ineligible for new tasks;
   critical battery (10%) trips `SAFE_HOLD` via the core mission.
5. Out-of-order telemetry is rejected.
6. Same seed → identical digest; a safety abort claims no task result.

## Beyond simulation

Real radios, vehicles, or field work are separate owner-gated steps
requiring risk assessment, an independent hard safety layer, a named
attestor, and regulatory review where applicable. None is claimed here.
