from __future__ import annotations

import os
from pathlib import Path
import shutil
import tempfile
import time

import cv2
import numpy as np


class AnnotatedVideoWriter:
    """Writes locally first, then publishes a complete MP4 to the chosen path.

    A file in OneDrive can be discovered before OpenCV has written its MP4 index,
    which makes it appear broken to Explorer or a media player. Recording to a
    local temporary file prevents that partial file from ever being published.
    """

    def __init__(self, path: str, frame_size: tuple[int, int], fps: float) -> None:
        self.path = Path(path).expanduser().resolve()
        self.path.parent.mkdir(parents=True, exist_ok=True)
        temporary_dir = Path(tempfile.gettempdir()) / "DroneVision" / "exports"
        temporary_dir.mkdir(parents=True, exist_ok=True)
        stamp = time.strftime("%Y%m%d-%H%M%S")
        self.temporary_path = temporary_dir / f"{self.path.stem}-{stamp}.recording.mp4"
        self.writer = cv2.VideoWriter(str(self.temporary_path), cv2.VideoWriter_fourcc(*"mp4v"), fps, frame_size)
        if not self.writer.isOpened():
            raise RuntimeError(f"Could not create video writer: {self.temporary_path}")
        self._released = False

    def write(self, frame: np.ndarray) -> None:
        self.writer.write(frame)

    def release(self) -> Path:
        """Close the MP4 and atomically publish the final, playable file."""
        if self._released:
            return self.path
        self.writer.release()
        self._released = True
        if not self.temporary_path.exists() or self.temporary_path.stat().st_size == 0:
            raise RuntimeError("Annotated video was not written; no frames were exported.")
        staging_path = self.path.with_suffix(self.path.suffix + ".partial")
        try:
            shutil.copy2(self.temporary_path, staging_path)
            os.replace(staging_path, self.path)
        finally:
            if staging_path.exists():
                staging_path.unlink(missing_ok=True)
            self.temporary_path.unlink(missing_ok=True)
        return self.path
