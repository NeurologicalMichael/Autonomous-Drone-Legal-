from __future__ import annotations

from pathlib import Path
from typing import Union

import cv2
import numpy as np


class VideoSource:
    """OpenCV source for files, webcams, and later RTSP/CSI pipeline strings."""

    def __init__(self, source: Union[str, int]) -> None:
        self.source = source
        self.capture = cv2.VideoCapture(source)
        if not self.capture.isOpened():
            raise RuntimeError(f"Could not open video source: {source}")

    @property
    def fps(self) -> float:
        value = self.capture.get(cv2.CAP_PROP_FPS)
        return value if value and value > 0 else 30.0

    @property
    def frame_size(self) -> tuple[int, int]:
        return int(self.capture.get(cv2.CAP_PROP_FRAME_WIDTH)), int(self.capture.get(cv2.CAP_PROP_FRAME_HEIGHT))

    @property
    def is_file(self) -> bool:
        return isinstance(self.source, str) and Path(self.source).suffix.lower() in {".mp4", ".avi", ".mov", ".mkv"}

    def read(self) -> tuple[bool, np.ndarray | None]:
        return self.capture.read()

    def release(self) -> None:
        self.capture.release()
