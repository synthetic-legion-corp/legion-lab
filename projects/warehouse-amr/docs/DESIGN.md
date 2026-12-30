# Design — Legion Lab project: Warehouse AMR

Robots wrap the core `SafetyController` and `Mission`. The warehouse is a character grid; shelves are impassable, pedestrian zones are passable but a simulated pedestrian stop trips `SAFE_HOLD`. Tasks are refused above the payload limit. Any safety trip aborts the whole run with `task_result: null` — partial work is never reported as success.
