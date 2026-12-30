# Algorithms (simulation only)

- **Reachability / partition detection:** breadth-first search over
  radio-range links from the coordinator node. Unreached nodes are
  partitioned and quarantined. Deterministic: node iteration order is
  fixed by insertion, quarantine list is sorted.
- **Task allocation:** greedy, tasks in given order; each task goes to
  the nearest eligible node (not quarantined, not docked, RUNNING,
  battery above reserve, not already assigned), ties broken by
  `node_id`. One task per node per allocation round; unassignable
  tasks are reported unassigned, never forced.
- **Motion:** straight-line steps capped by the core speed clamp
  (motion disabled unless RUNNING with safe inputs and no latched
  E-stop); battery drains proportionally to distance.
- **Return to dock:** allowed even while quarantined; refused from
  `SAFE_HOLD`. Ends in mission phase `DOCKED`.
- **Replay digest:** SHA-256 of canonical JSON over the report plus
  the full per-tick telemetry log (`legion_lab.sim.digest_of`), so any
  divergence in behaviour changes the digest.

All inputs are synthetic; no algorithm here controls real hardware.
