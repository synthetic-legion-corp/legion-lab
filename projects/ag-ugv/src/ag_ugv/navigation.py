"""Row following and coverage planning (simulation only)."""
from __future__ import annotations

from .field import Field, seeded_noise
from legion_lab.safety import SafetyController


def coverage_waypoints(fld: Field, *, swath_m: float = 3.0) -> list[tuple[float, float]]:
    """Boustrophedon (back-and-forth) coverage over the field interior.

    Waypoints inside no-go zones are dropped, never routed through.
    """
    if swath_m <= 0:
        raise ValueError("swath must be positive")
    x0, x1 = fld.headland_m, fld.length_m - fld.headland_m
    points: list[tuple[float, float]] = []
    y, forward = swath_m / 2.0, True
    while y < fld.width_m:
        xs = (x0, x1) if forward else (x1, x0)
        for x in xs:
            if not fld.in_no_go(x, y):
                points.append((round(x, 4), round(y, 4)))
        forward = not forward
        y += swath_m
    return points


def coverage_fraction(fld: Field, waypoints: list[tuple[float, float]],
                      swath_m: float = 3.0) -> float:
    if not waypoints:
        return 0.0
    covered_ys = {round(y, 4) for _, y in waypoints}
    return min(1.0, len(covered_ys) * swath_m / fld.width_m)


class RowFollower:
    """Proportional row-following controller on simulated lateral error.

    Row loss (error beyond threshold, or sensor dropout) trips SAFE_HOLD:
    never guess near crop on stale or missing data.
    """

    def __init__(self, safety: SafetyController, *, gain: float = 0.8,
                 max_steer_rad: float = 0.5, row_loss_threshold_m: float = 0.35,
                 max_dropout_steps: int = 3) -> None:
        self.safety = safety
        self.gain = gain
        self.max_steer_rad = max_steer_rad
        self.row_loss_threshold_m = row_loss_threshold_m
        self.max_dropout_steps = max_dropout_steps
        self._dropouts = 0

    def step(self, lateral_error_m: float | None) -> float:
        """Return steering command (rad); 0.0 and SAFE_HOLD on row loss."""
        if lateral_error_m is None:
            self._dropouts += 1
            if self._dropouts > self.max_dropout_steps:
                self.safety.trip("row_loss_dropout")
            return 0.0
        self._dropouts = 0
        if abs(lateral_error_m) > self.row_loss_threshold_m:
            self.safety.trip("row_loss")
            return 0.0
        steer = -self.gain * lateral_error_m
        return max(-self.max_steer_rad, min(self.max_steer_rad, steer))


def simulate_row_run(fld: Field, safety: SafetyController, *, seed: int,
                     steps: int = 40, initial_error_m: float = 0.12) -> dict:
    """Drive one simulated row; lateral error decays under control + noise."""
    follower = RowFollower(safety)
    error, errors = initial_error_m, []
    for i in range(steps):
        steer = follower.step(error)
        if safety.state.value == "SAFE_HOLD":
            break
        error = error + steer * 0.25 + seeded_noise(seed, "row", i, 0.01)
        errors.append(round(error, 6))
    return {"steps_completed": len(errors), "final_error_m": errors[-1] if errors else None,
            "max_abs_error_m": max((abs(e) for e in errors), default=None),
            "state": safety.state.value}
