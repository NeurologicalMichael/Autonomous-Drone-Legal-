from __future__ import annotations

from collections import deque

import cv2
import numpy as np

from src.tracking.models import Track
from src.utils.geometry import box_center


def annotate_frame(frame: np.ndarray, tracks: list[Track], target_id: int | None,
                   trails: dict[int, deque[tuple[int, int]]], config: dict) -> np.ndarray:
    """Draw tracking visualization in-place and return the same OpenCV frame."""
    color = tuple(int(value) for value in config["visualization"]["box_color_bgr"])
    thickness = int(config["visualization"]["line_thickness"])
    for track in tracks:
        x1, y1, x2, y2 = (int(value) for value in track.box)
        selected = track.track_id == target_id
        draw_color = (0, 255, 255) if selected else color
        cv2.rectangle(frame, (x1, y1), (x2, y2), draw_color, thickness)
        cv2.putText(frame, f"{track.label} {track.confidence:.2f}", (x1, max(18, y1 - 8)),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.55, draw_color, 2, cv2.LINE_AA)
        center = box_center(track.box)
        trails.setdefault(track.track_id, deque(maxlen=int(config["tracking"]["trajectory_length"]))).append((int(center[0]), int(center[1])))
    if config["visualization"].get("show_trajectory", True):
        for points in trails.values():
            if len(points) > 1:
                cv2.polylines(frame, [np.asarray(points, dtype=np.int32)], False, color, 2, cv2.LINE_AA)
    return frame
