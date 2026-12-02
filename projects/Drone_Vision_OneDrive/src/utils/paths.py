from __future__ import annotations

from pathlib import Path
import sys


def resource_path(relative_path: str) -> Path:
    """Locate a bundled resource in PyInstaller or the source checkout."""
    bundle_root = getattr(sys, "_MEIPASS", None)
    if bundle_root:
        return Path(bundle_root) / relative_path
    return Path(__file__).resolve().parents[2] / relative_path
