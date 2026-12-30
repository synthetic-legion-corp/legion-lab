# Design — Legion Lab project: Disaster Mapping

The robot only trusts cells it has sensed; pathfinding runs over known-free cells only, so unknown or hazard cells can never be routed through. Any safety trip aborts with `map_result: null`.
