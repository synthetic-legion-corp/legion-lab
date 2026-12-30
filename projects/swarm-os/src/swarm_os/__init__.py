"""Legion Lab project: Swarm OS child simulation, civilian only.

Simulated edge/mesh swarm nodes on the shared Legion Lab core:
telemetry, mesh partition quarantine, deterministic task allocation,
return-to-dock, fail-safe SAFE_HOLD. No real vehicle control, no
field claims. See README.md.
"""
from legion_lab import Mission, Phase, SafetyController, State

from .allocation import Task, allocate
from .mesh import Mesh
from .node import Node
from .sim import make_nodes, run_swarm

__all__ = ["Task", "allocate", "Mesh", "Node", "make_nodes", "run_swarm",
           "Mission", "Phase", "SafetyController", "State"]
