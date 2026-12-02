from __future__ import annotations

from dataclasses import asdict, dataclass
from enum import Enum
import time
from typing import Iterable

from src.tracking.models import Track
from src.utils.geometry import box_center, frame_center


class TargetState(str, Enum):
    NO_TARGET = "NO_TARGET"
    TARGET_VISIBLE = "TARGET_VISIBLE"
    TARGET_TEMPORARILY_LOST = "TARGET_TEMPORARILY_LOST"


@dataclass
class TargetTelemetry:
    track_id: int | None = None
    class_name: str | None = None
    confidence: float | None = None
    center_x: float | None = None
    center_y: float | None = None
    frame_center_x: float | None = None
    frame_center_y: float | None = None
    error_x: float | None = None
    error_y: float | None = None
    velocity_x: float = 0.0
    velocity_y: float = 0.0
    visible: bool = False
    timestamp: float | None = None
    state: str = TargetState.NO_TARGET.value

    def to_dict(self) -> dict:
        data = asdict(self)
        # Friendly wire names allow a transport module to use this directly,
        # while retaining Python-safe field names for application code.
        data["target_id"] = self.track_id
        data["class"] = self.class_name
        data["target_center_x"] = self.center_x
        data["target_center_y"] = self.center_y
        return data


class TargetManager:
    """Selected-track state machine and output intended for any telemetry transport."""

    def __init__(self, lost_frame_limit: int = 20) -> None:
        self.lost_frame_limit = lost_frame_limit
        self.selected_id: int | None = None
        self._lost_frames = 0
        self._previous_center: tuple[float, float] | None = None
        self._previous_timestamp: float | None = None
        self.telemetry = TargetTelemetry()

    def select_at(self, x: float, y: float, tracks: Iterable[Track]) -> int | None:
        matches = [track for track in tracks if track.box[0] <= x <= track.box[2] and track.box[1] <= y <= track.box[3]]
        if not matches:
            return None
        selected = min(matches, key=lambda track: (track.box[2] - track.box[0]) * (track.box[3] - track.box[1]))
        self.selected_id = selected.track_id
        self._lost_frames = 0
        self._previous_center = None
        self._previous_timestamp = None
        return selected.track_id

    def clear(self) -> None:
        self.selected_id = None
        self._lost_frames = 0
        self._previous_center = None
        self._previous_timestamp = None
        self.telemetry = TargetTelemetry()

    def update(self, tracks: Iterable[Track], frame_shape: tuple[int, ...], timestamp: float | None = None) -> TargetTelemetry:
        timestamp = time.time() if timestamp is None else timestamp
        if self.selected_id is None:
            self.telemetry = TargetTelemetry(timestamp=timestamp)
            return self.telemetry
        target = next((track for track in tracks if track.track_id == self.selected_id), None)
        if target is None:
            self._lost_frames += 1
            state = TargetState.TARGET_TEMPORARILY_LOST if self._lost_frames <= self.lost_frame_limit else TargetState.NO_TARGET
            if state is TargetState.NO_TARGET:
                self.selected_id = None
                self.telemetry = TargetTelemetry(timestamp=timestamp, state=state.value)
                return self.telemetry
            self.telemetry.visible = False
            self.telemetry.timestamp = timestamp
            self.telemetry.state = state.value
            return self.telemetry
        self._lost_frames = 0
        center = box_center(target.box)
        image_center = frame_center(frame_shape)
        vx = vy = 0.0
        if self._previous_center is not None and self._previous_timestamp is not None:
            dt = timestamp - self._previous_timestamp
            if dt > 0:
                vx = (center[0] - self._previous_center[0]) / dt
                vy = (center[1] - self._previous_center[1]) / dt
        self._previous_center, self._previous_timestamp = center, timestamp
        self.telemetry = TargetTelemetry(
            track_id=target.track_id, class_name=target.class_name, confidence=target.confidence,
            center_x=center[0], center_y=center[1], frame_center_x=image_center[0], frame_center_y=image_center[1],
            error_x=center[0] - image_center[0], error_y=center[1] - image_center[1],
            velocity_x=vx, velocity_y=vy, visible=True, timestamp=timestamp, state=TargetState.TARGET_VISIBLE.value,
        )
        return self.telemetry
