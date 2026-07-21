"""Utility functions for gitcloner."""

from pathlib import Path

def ensure_path(path: str) -> Path:
    """Convert a string to a Path object."""
    return Path(path)