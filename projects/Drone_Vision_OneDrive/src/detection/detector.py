from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any


def select_device() -> str:
    """Prefer CUDA when PyTorch can use it; otherwise return CPU."""
    try:
        import torch
        return "cuda:0" if torch.cuda.is_available() else "cpu"
    except ImportError:
        return "cpu"


class Detector(ABC):
    """Detector boundary. TensorRTDetector can implement this interface later."""

    @abstractmethod
    def track(self, frame: Any, classes: list[int] | None = None) -> Any:
        """Run one tracked inference and return engine-native results."""


class UltralyticsYOLODetector(Detector):
    """PyTorch YOLO adapter. Ultralytics supplies its production BoT-SORT integration."""

    def __init__(self, config: dict[str, Any]) -> None:
        try:
            from ultralytics import YOLO
        except ImportError as exc:
            raise RuntimeError("Ultralytics is not installed. Run: pip install -r requirements.txt") from exc
        self.device = select_device()
        self.model = YOLO(config["model"]["weights"])
        self.confidence = float(config["model"]["confidence_threshold"])
        self.iou = float(config["model"]["iou_threshold"])
        self.image_size = int(config["model"]["input_size"])
        self.tracker = str(config["tracking"]["tracker"])

    @property
    def class_names(self) -> dict[int, str]:
        return {int(key): str(value) for key, value in self.model.names.items()}

    def resolve_classes(self, desired_names: list[str]) -> list[int]:
        lookup = {name.lower(): idx for idx, name in self.class_names.items()}
        return [lookup[name.lower()] for name in desired_names if name.lower() in lookup]

    def track(self, frame: Any, classes: list[int] | None = None) -> Any:
        return self.model.track(
            frame, persist=True, tracker=self.tracker, conf=self.confidence, iou=self.iou,
            imgsz=self.image_size, classes=classes, device=self.device, verbose=False,
        )[0]
