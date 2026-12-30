# Algorithms and simulation

- **Field simulator** (`field.py`): rectangular field, crop rows, headland,
  no-go rectangles, circular obstacles, SHA-256-seeded deterministic noise.
- **Coverage planning** (`navigation.coverage_waypoints`): boustrophedon
  back-and-forth waypoints over the field interior; waypoints inside no-go
  zones are dropped, never routed through.
- **Row following** (`navigation.RowFollower`): proportional steering on
  simulated lateral error; row loss or sensor dropout beyond threshold
  trips SAFE_HOLD.
- **Mission** (`mission.py`): ENTER → WORK ⇄ TURN → RETURN → DOCKED, or
  ABORTED_SAFETY from any phase; battery reserve/critical rules.
- **Safety** (`safety.py`): IDLE/READY/RUNNING/PAUSED/HELD/SAFE_HOLD,
  E-stop latch, acknowledged reset, speed caps, geofence/no-go/obstacle
  pose checks. See SAFETY.md.
- **UGV tasks** (`ugvs.py`): one deterministic simulated task per named
  type, each with its tool interlock.
- **End-to-end** (`sim.run_mission`): coverage + row run + task, digest-
  pinned report; same seed → identical digest; injected fault →
  ABORTED_SAFETY with no task result claimed.

Determinism rule: no unseeded randomness, no wall-clock dependence.
