"""Simulated civilian swarm node (child edge node), simulation only.

Each node wraps the shared Legion Lab core: a SafetyController (fail-safe
SAFE_HOLD, E-stop latch) and a Mission (phase + battery reserve/critical).
A node emits deterministic telemetry frames; out-of-order or stale frames
are rejected, never acted on. No interface here can drive real motors.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field

from legion_lab import Mission, Phase, SafetyController, State, ValidationError

DOCK = (0.0, 0.0)


@dataclass
class Node:
    node_id: str
    x: float
    y: float
    battery_pct: float = 90.0
    speed_cap_mps: float = 1.5
    safety: SafetyController = field(init=False)
    mission: Mission = field(init=False)
    quarantined: bool = False
    docked: bool = False
    last_tick: int = -1
    task_id: str | None = None

    def __post_init__(self) -> None:
        if not self.node_id.strip():
            raise ValidationError("node_id required")
        self.safety = SafetyController(speed_cap_mps=self.speed_cap_mps)
        self.mission = Mission(self.safety, battery_pct=self.battery_pct)

    @property
    def battery(self) -> float:
        return round(self.mission.battery_pct, 4)

    def telemetry(self, tick: int) -> dict:
        """One deterministic telemetry frame; ticks must increase."""
        if tick <= self.last_tick:
            raise ValidationError(
                f"out-of-order telemetry for {self.node_id}: tick {tick} <= {self.last_tick}")
        self.last_tick = tick
        return {
            "schema_version": "swarm-node-telemetry/v1",
            "node_id": self.node_id,
            "sim_tick": tick,
            "pose": {"x_m": round(self.x, 4), "y_m": round(self.y, 4)},
            "battery_pct": self.battery,
            "state": self.safety.state.value,
            "phase": self.mission.phase.value,
            "link_status": "partitioned" if self.quarantined else "connected",
            "quarantined": self.quarantined,
            "docked": self.docked,
            "task_id": self.task_id,
            "simulation_only": True,
        }

    def eligible_for_task(self) -> bool:
        """Quarantined, held, docked, or low-battery nodes get no new tasks."""
        return (not self.quarantined and not self.docked
                and self.safety.state is State.RUNNING
                and self.mission.battery_pct > 20.0)

    def move_toward(self, tx: float, ty: float, *, dt_s: float = 10.0) -> bool:
        """Move at most speed-cap * dt toward target. True when arrived.

        Motion is refused (no movement) unless the core safety controller
        enables it; battery drain may force return or trip SAFE_HOLD.
        """
        dist = math.hypot(tx - self.x, ty - self.y)
        if dist < 1e-9:
            return True
        speed = self.safety.clamp_speed(self.speed_cap_mps)
        if speed <= 0.0:
            return False
        step = min(dist, speed * dt_s)
        self.x += (tx - self.x) / dist * step
        self.y += (ty - self.y) / dist * step
        self.mission.drain_battery(step * 0.05)
        return math.hypot(tx - self.x, ty - self.y) < 1e-9

    def return_to_dock(self, *, max_ticks: int = 200) -> bool:
        """Autonomous local return-to-dock, allowed while quarantined.

        This is the one motion a partitioned node may still make: go home
        and stop. It never accepts new work on the way.
        """
        if self.safety.state is State.SAFE_HOLD:
            return False
        if self.mission.phase in (Phase.WORK, Phase.TURN):
            self.mission.transition(Phase.RETURN)
        elif self.mission.phase is Phase.ENTER:
            self.mission.transition(Phase.WORK)
            self.mission.transition(Phase.RETURN)
        for _ in range(max_ticks):
            if self.move_toward(*DOCK):
                break
            if self.safety.state is State.SAFE_HOLD:
                return False
        else:
            return False
        if self.mission.phase is Phase.RETURN:
            self.mission.transition(Phase.DOCKED)
        self.docked = True
        self.task_id = None
        self.safety.complete()
        return True
