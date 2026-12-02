from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Track:
    track_id: int
    class_id: int
    class_name: str
    confidence: float
    box: tuple[float, float, float, float]

    @property
    def label(self) -> str:
        return f"{self.class_name.title()} #{self.track_id}"
