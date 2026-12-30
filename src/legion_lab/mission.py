"""Mission state machine shared by Legion Lab projects (simulation only)."""
from __future__ import annotations

import enum

from .errors import ValidationError
from .safety import SafetyController, State


class Phase(enum.Enum):
    ENTER = "ENTER"
    WORK = "WORK"
    TURN = "TURN"
    RETURN = "RETURN"
    DOCKED = "DOCKED"
    ABORTED_SAFETY = "ABORTED_SAFETY"


_ALLOWED = {
    Phase.ENTER: {Phase.WORK, Phase.ABORTED_SAFETY},
    Phase.WORK: {Phase.TURN, Phase.RETURN, Phase.ABORTED_SAFETY},
    Phase.TURN: {Phase.WORK, Phase.RETURN, Phase.ABORTED_SAFETY},
    Phase.RETURN: {Phase.DOCKED, Phase.ABORTED_SAFETY},
    Phase.DOCKED: set(),
    Phase.ABORTED_SAFETY: set(),
}

BATTERY_RESERVE_PCT = 20.0
BATTERY_CRITICAL_PCT = 10.0


class Mission:
    def __init__(self, safety: SafetyController, *, battery_pct: float = 90.0) -> None:
        if not 0.0 <= battery_pct <= 100.0:
            raise ValidationError("battery_pct out of range")
        self.safety = safety
        self.battery_pct = battery_pct
        self.phase = Phase.ENTER
        self.history: list[str] = [Phase.ENTER.value]

    def transition(self, nxt: Phase) -> None:
        if self.safety.state is State.SAFE_HOLD and nxt is not Phase.ABORTED_SAFETY:
            nxt = Phase.ABORTED_SAFETY
        if nxt not in _ALLOWED[self.phase]:
            raise ValidationError(f"illegal mission transition {self.phase.value} -> {nxt.value}")
        self.phase = nxt
        self.history.append(nxt.value)

    def drain_battery(self, pct: float) -> str:
        """Return 'ok', 'return' (reserve), or trip SAFE_HOLD at critical."""
        self.battery_pct = max(0.0, self.battery_pct - pct)
        if self.battery_pct <= BATTERY_CRITICAL_PCT:
            self.safety.trip("battery_critical")
            return "safe_hold"
        if self.battery_pct <= BATTERY_RESERVE_PCT:
            return "return"
        return "ok"
