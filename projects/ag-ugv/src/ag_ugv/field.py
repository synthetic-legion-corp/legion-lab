"""Deterministic simulated field: crop rows, no-go zones, obstacles.

Simulation only. Synthetic geometry; no real field, crop, or sensor data.
"""
from __future__ import annotations

import hashlib
import math
import random
from dataclasses import dataclass, field as dc_field

from legion_lab.errors import ValidationError


@dataclass(frozen=True)
class Rect:
    x_min: float
    y_min: float
    x_max: float
    y_max: float

    def contains(self, x: float, y: float, margin: float = 0.0) -> bool:
        return (self.x_min - margin <= x <= self.x_max + margin
                and self.y_min - margin <= y <= self.y_max + margin)


@dataclass(frozen=True)
class Obstacle:
    x: float
    y: float
    radius: float


@dataclass(frozen=True)
class Field:
    """Rectangular simulated field. Rows run along +x at fixed y spacing."""
    length_m: float = 100.0
    width_m: float = 60.0
    row_spacing_m: float = 0.75
    headland_m: float = 6.0
    no_go: tuple[Rect, ...] = ()
    obstacles: tuple[Obstacle, ...] = ()

    def __post_init__(self) -> None:
        if self.length_m <= 2 * self.headland_m or self.width_m <= 0:
            raise ValidationError("field too small for headland")
        if self.row_spacing_m <= 0:
            raise ValidationError("row spacing must be positive")

    def row_ys(self) -> list[float]:
        ys, y = [], self.row_spacing_m / 2.0
        while y < self.width_m:
            ys.append(round(y, 6))
            y += self.row_spacing_m
        return ys

    def inside_geofence(self, x: float, y: float) -> bool:
        return 0.0 <= x <= self.length_m and 0.0 <= y <= self.width_m

    def in_no_go(self, x: float, y: float, margin: float = 0.0) -> bool:
        return any(z.contains(x, y, margin) for z in self.no_go)

    def obstacle_distance(self, x: float, y: float) -> float:
        if not self.obstacles:
            return math.inf
        return min(math.hypot(x - o.x, y - o.y) - o.radius for o in self.obstacles)


@dataclass
class Pose:
    x: float
    y: float
    heading_rad: float = 0.0
    speed_mps: float = 0.0


def seeded_noise(seed: int, label: str, index: int, scale: float) -> float:
    """Deterministic noise from SHA-256; no unseeded randomness anywhere."""
    digest = hashlib.sha256(f"{seed}:{label}:{index}".encode()).digest()
    unit = int.from_bytes(digest[:8], "big") / 2**64  # [0, 1)
    return (unit * 2.0 - 1.0) * scale


def synthetic_points(seed: int, count: int, fld: Field, label: str) -> list[tuple[float, float]]:
    rng = random.Random(f"{seed}:{label}")
    return [(round(rng.uniform(fld.headland_m, fld.length_m - fld.headland_m), 4),
             round(rng.uniform(0.0, fld.width_m), 4)) for _ in range(count)]

