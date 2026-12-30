"""Deterministic simulation helpers shared by Legion Lab projects.

Civilian, simulation only: helpers for seeded, replayable reports.
No interface here can drive real motors or actuators.
"""
from __future__ import annotations

import hashlib
import json


def digest_of(obj: object) -> str:
    """SHA-256 of canonical JSON, for digest-pinned simulation reports."""
    blob = json.dumps(obj, sort_keys=True, separators=(",", ":")).encode()
    return hashlib.sha256(blob).hexdigest()
