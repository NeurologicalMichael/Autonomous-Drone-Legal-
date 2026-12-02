from __future__ import annotations

from dataclasses import dataclass
import time


@dataclass
class PerformanceSnapshot:
    fps: float = 0.0
    inference_ms: float = 0.0
    tracking_ms: float = 0.0
    frame_ms: float = 0.0
    frames: int = 0


class PerformanceMonitor:
    def __init__(self) -> None:
        self.started = time.perf_counter()
        self.snapshot = PerformanceSnapshot()

    def record(self, inference_ms: float, tracking_ms: float, frame_ms: float) -> PerformanceSnapshot:
        self.snapshot.frames += 1
        n = self.snapshot.frames
        self.snapshot.inference_ms += (inference_ms - self.snapshot.inference_ms) / n
        self.snapshot.tracking_ms += (tracking_ms - self.snapshot.tracking_ms) / n
        self.snapshot.frame_ms += (frame_ms - self.snapshot.frame_ms) / n
        elapsed = time.perf_counter() - self.started
        self.snapshot.fps = n / elapsed if elapsed else 0.0
        return self.snapshot
