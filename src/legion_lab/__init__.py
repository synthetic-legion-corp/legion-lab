"""Legion Lab: public civilian open-core, simulation only.

Shared safety, mission, and deterministic-simulation core for civilian
projects such as projects/ag-ugv. No private Synthetic Legion core
material, no real vehicle control. See README.md and SAFETY.md.
"""
from .errors import LegionLabError, SafetyError, ValidationError
from .mission import Mission, Phase
from .safety import SafetyController, State
from .sim import digest_of

__version__ = "0.1.0"
__all__ = ["LegionLabError", "SafetyError", "ValidationError",
           "Mission", "Phase", "SafetyController", "State",
           "digest_of", "__version__"]
