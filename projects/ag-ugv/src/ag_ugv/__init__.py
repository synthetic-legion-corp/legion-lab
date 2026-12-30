"""Legion Lab project: agricultural UGV algorithms, simulation only.

Six named civilian UGV types on the shared Legion Lab core.
No real vehicle control, no field claims. See README.md.
"""
from legion_lab import Mission, Phase, SafetyController, State

from .field import Field, Obstacle, Pose, Rect
from .navigation import RowFollower, coverage_fraction, coverage_waypoints
from .sim import run_mission
from .ugvs import PROFILES, UgvProfile, profile

__all__ = ["Field", "Obstacle", "Pose", "Rect", "Mission", "Phase",
           "RowFollower", "coverage_fraction", "coverage_waypoints",
           "SafetyController", "State", "run_mission",
           "PROFILES", "UgvProfile", "profile"]
