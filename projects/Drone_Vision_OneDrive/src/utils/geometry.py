from __future__ import annotations

from typing import Sequence


def box_center(box: Sequence[float]) -> tuple[float, float]:
    """Return the center of an xyxy bounding box."""
    x1, y1, x2, y2 = box
    return (float(x1) + float(x2)) / 2, (float(y1) + float(y2)) / 2


def frame_center(frame_shape: Sequence[int]) -> tuple[float, float]:
    """Return image center from an OpenCV shape (height, width, channels)."""
    return float(frame_shape[1]) / 2, float(frame_shape[0]) / 2
