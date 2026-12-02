from __future__ import annotations

from collections import deque
from dataclasses import dataclass
from pathlib import Path
import time
from typing import Union

import numpy as np

from src.detection import UltralyticsYOLODetector
from src.telemetry import TargetManager, TargetTelemetry
from src.tracking import BoTSORTTracker, Track
from src.utils.performance import PerformanceMonitor, PerformanceSnapshot
from src.video import AnnotatedVideoWriter, VideoSource
from src.visualization import annotate_frame


@dataclass
class ProcessedFrame:
    frame: np.ndarray
    tracks: list[Track]
    telemetry: TargetTelemetry
    performance: PerformanceSnapshot


class VisionPipeline:
    """Reusable perception pipeline with no GUI dependency.

    It is deliberately suitable for a PySide worker today or a Jetson service
    tomorrow. Call ``open()``, repeatedly call ``process_next()``, then ``close()``.
    """

    def __init__(self, config: dict) -> None:
        self.config = config
        self.detector = UltralyticsYOLODetector(config)
        self.tracker = BoTSORTTracker(self.detector, self.detector.class_names)
        self.target = TargetManager(int(config["tracking"]["target_lost_frames"]))
        self.performance = PerformanceMonitor()
        self.source: VideoSource | None = None
        self.writer: AnnotatedVideoWriter | None = None
        self.trails: dict[int, deque[tuple[int, int]]] = {}
        self.current_tracks: list[Track] = []
        self.active_class_names = list(config["model"]["classes"])
        self.active_class_ids = self.detector.resolve_classes(self.active_class_names)

    @property
    def device(self) -> str:
        return self.detector.device

    def open(self, source: Union[str, int]) -> None:
        self.source = VideoSource(source)

    def set_classes(self, class_names: list[str]) -> None:
        self.active_class_names = class_names
        self.active_class_ids = self.detector.resolve_classes(class_names)

    def set_export_path(self, path: str | None) -> list[Path]:
        completed: list[Path] = []
        if self.writer:
            completed.append(self.writer.release())
            self.writer = None
        if path and self.source:
            fps = self.config["video"].get("output_fps") or self.source.fps
            self.writer = AnnotatedVideoWriter(path, self.source.frame_size, float(fps))
        return completed

    def select_target_at(self, x: float, y: float) -> int | None:
        return self.target.select_at(x, y, self.current_tracks)

    def process_next(self) -> ProcessedFrame | None:
        if not self.source:
            raise RuntimeError("Open a video source before processing frames")
        frame_started = time.perf_counter()
        ok, frame = self.source.read()
        if not ok or frame is None:
            return None
        tracks, inference_ms, tracking_ms = self.tracker.update(frame, self.active_class_ids)
        self.current_tracks = tracks
        telemetry = self.target.update(tracks, frame.shape)
        annotated = annotate_frame(frame, tracks, self.target.selected_id, self.trails, self.config)
        if self.writer:
            self.writer.write(annotated)
        frame_ms = (time.perf_counter() - frame_started) * 1000
        performance = self.performance.record(inference_ms, tracking_ms, frame_ms)
        return ProcessedFrame(annotated, tracks, telemetry, performance)

    def close(self) -> list[Path]:
        completed: list[Path] = []
        if self.writer:
            completed.append(self.writer.release())
            self.writer = None
        if self.source:
            self.source.release()
            self.source = None
        return completed
