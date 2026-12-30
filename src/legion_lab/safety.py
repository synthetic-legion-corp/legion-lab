"""Fail-safe safety controller for simulated civilian robots.

Rules (see SAFETY.md): any fault, stale data, geofence breach, obstacle, or
E-stop latches SAFE_HOLD. Releasing an E-stop never auto-restarts; reset
requires explicit acknowledgement, a named operator, and all inputs safe.
Simulation only: this code cannot drive real motors or actuators.
"""
from __future__ import annotations

import enum

from .errors import SafetyError


class State(enum.Enum):
    IDLE = "IDLE"
    READY = "READY"
    RUNNING = "RUNNING"
    PAUSED = "PAUSED"
    HELD = "HELD"
    SAFE_HOLD = "SAFE_HOLD"


class SafetyController:
    def __init__(self, speed_cap_mps: float = 2.0) -> None:
        if speed_cap_mps <= 0:
            raise SafetyError("speed cap must be positive")
        self.speed_cap_mps = speed_cap_mps
        self.state = State.IDLE
        self.estop_latched = False
        self.fault: str | None = None
        self.inputs_safe = True
        self.events: list[dict] = []

    def _log(self, event: str, detail: str = "") -> None:
        self.events.append({"event": event, "state": self.state.value, "detail": detail})

    @property
    def motion_enable(self) -> bool:
        return self.state is State.RUNNING and not self.estop_latched and self.inputs_safe

    def arm(self) -> None:
        if self.state is not State.IDLE or self.estop_latched or not self.inputs_safe:
            raise SafetyError("cannot arm: not idle or inputs unsafe")
        self.state = State.READY
        self._log("arm")

    def start(self) -> None:
        if self.state is not State.READY:
            raise SafetyError("cannot start: not READY")
        self.state = State.RUNNING
        self._log("start")

    def pause(self) -> None:
        if self.state is State.RUNNING:
            self.state = State.PAUSED
            self._log("pause")

    def resume(self) -> None:
        if self.state is not State.PAUSED or self.estop_latched or not self.inputs_safe:
            raise SafetyError("cannot resume: paused state and safe inputs required")
        self.state = State.RUNNING
        self._log("resume")

    def complete(self) -> None:
        if self.state in (State.RUNNING, State.PAUSED):
            self.state = State.IDLE
            self._log("complete")

    def trip(self, reason: str) -> None:
        """Latch SAFE_HOLD. Idempotent; first reason is kept."""
        if self.state is not State.SAFE_HOLD:
            self.fault = reason
        self.state = State.SAFE_HOLD
        self._log("trip", reason)

    def estop(self) -> None:
        self.estop_latched = True
        self.trip("estop")

    def release_estop(self) -> None:
        """Releasing the button never restarts motion by itself."""
        self.estop_latched = False
        self._log("estop_released_no_restart")

    def set_inputs_safe(self, safe: bool, reason: str = "input_unsafe") -> None:
        self.inputs_safe = safe
        if not safe:
            self.trip(reason)

    def reset(self, *, acknowledged: bool, operator: str) -> None:
        if self.state is not State.SAFE_HOLD:
            raise SafetyError("reset only from SAFE_HOLD")
        if self.estop_latched:
            raise SafetyError("E-stop still latched")
        if not acknowledged or not operator.strip():
            raise SafetyError("reset requires acknowledgement and named operator")
        if not self.inputs_safe:
            raise SafetyError("inputs still unsafe")
        self.state = State.IDLE
        self.fault = None
        self._log("reset", operator)

    def clamp_speed(self, requested_mps: float) -> float:
        if not self.motion_enable:
            return 0.0
        return max(0.0, min(requested_mps, self.speed_cap_mps))

    def check_pose(self, *, inside_geofence: bool, in_no_go: bool,
                   obstacle_distance_m: float, stopping_distance_m: float = 1.5) -> bool:
        """Trip on any unsafe pose condition; return True if still safe."""
        if not inside_geofence:
            self.trip("geofence_breach")
        elif in_no_go:
            self.trip("no_go_zone")
        elif obstacle_distance_m < stopping_distance_m:
            self.trip("obstacle_stop")
        return self.state is not State.SAFE_HOLD
