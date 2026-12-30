class LegionLabError(Exception):
    """Base error for Legion Lab simulation code."""


class SafetyError(LegionLabError):
    """Raised when a safety rule refuses an action."""


class ValidationError(LegionLabError):
    """Raised when mission or field input is invalid."""
