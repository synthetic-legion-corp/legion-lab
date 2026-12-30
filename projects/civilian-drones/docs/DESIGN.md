# Design — Legion Lab project: Civilian Drones

Preflight validation refuses unsafe plans outright; in-flight faults either latch `SAFE_HOLD` (wind, geofence, E-stop) or return home (lost link, battery reserve). An aborted flight claims no result and does not claim a landing.
