from __future__ import annotations

from copy import deepcopy
from pathlib import Path
from typing import Any

import yaml


DEFAULT_CONFIG: dict[str, Any] = {
    "model": {"weights": "yolo11n.pt", "confidence_threshold": 0.35,
              "iou_threshold": 0.45, "classes": ["person", "car", "truck", "bicycle", "motorcycle"],
              "input_size": 640},
    "tracking": {"tracker": "botsort.yaml", "trajectory_length": 40, "target_lost_frames": 20},
    "video": {"webcam_index": 0, "output_fps": None},
    "visualization": {"box_color_bgr": [0, 0, 255], "line_thickness": 2, "show_trajectory": False},
    "recording": {"enabled": False, "output_path": "output/annotated.mp4"},
    "telemetry": {"enabled": True, "emit_json": False},
}


def _merge(base: dict[str, Any], updates: dict[str, Any]) -> dict[str, Any]:
    for key, value in updates.items():
        if isinstance(value, dict) and isinstance(base.get(key), dict):
            _merge(base[key], value)
        else:
            base[key] = value
    return base


def load_config(path: str | Path = "config.yaml", overrides: dict[str, Any] | None = None) -> dict[str, Any]:
    """Load YAML settings, retaining safe defaults for omitted fields."""
    config = deepcopy(DEFAULT_CONFIG)
    path = Path(path)
    if path.exists():
        with path.open("r", encoding="utf-8") as file:
            data = yaml.safe_load(file) or {}
        if not isinstance(data, dict):
            raise ValueError("Configuration root must be a YAML mapping")
        _merge(config, data)
    if overrides:
        _merge(config, overrides)
    return config
