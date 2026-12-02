from __future__ import annotations

from typing import Any

from src.detection.detector import Detector
from src.tracking.models import Track


class BoTSORTTracker:
    """Normalizes Ultralytics' BoT-SORT output for the rest of the application.

    This keeps GUI, telemetry, and drawing code independent of Ultralytics result
    objects. A future TensorRT detector can keep this public output contract.
    """

    def __init__(self, detector: Detector, class_names: dict[int, str]) -> None:
        self.detector = detector
        self.class_names = class_names

    def update(self, frame: Any, class_ids: list[int] | None = None) -> tuple[list[Track], float, float]:
        import time
        started = time.perf_counter()
        result = self.detector.track(frame, class_ids)
        total_backend_ms = (time.perf_counter() - started) * 1000
        # Ultralytics reports the detector's measured inference duration. The
        # residual contains its BoT-SORT bookkeeping plus pre/post-processing.
        inference_ms = float(getattr(result, "speed", {}).get("inference", total_backend_ms))
        normalize_started = time.perf_counter()
        tracks: list[Track] = []
        if result.boxes is None or result.boxes.id is None:
            return tracks, inference_ms, max(0.0, total_backend_ms - inference_ms) + (time.perf_counter() - normalize_started) * 1000
        ids = result.boxes.id.int().cpu().tolist()
        boxes = result.boxes.xyxy.cpu().tolist()
        classes = result.boxes.cls.int().cpu().tolist()
        confidences = result.boxes.conf.cpu().tolist()
        for track_id, box, class_id, confidence in zip(ids, boxes, classes, confidences):
            tracks.append(Track(int(track_id), int(class_id), self.class_names.get(int(class_id), str(class_id)),
                                float(confidence), tuple(float(value) for value in box)))
        return tracks, inference_ms, max(0.0, total_backend_ms - inference_ms) + (time.perf_counter() - normalize_started) * 1000
