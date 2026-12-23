import threading
from dataclasses import dataclass
from functools import lru_cache
from typing import Protocol

import numpy as np

from app.core.config import get_settings


@dataclass
class Detection:
    label: str
    confidence: float
    bbox: tuple[float, float, float, float]  # x1, y1, x2, y2 in pixels


class ObjectDetector(Protocol):
    """Anything with a name and a detect() method can be used as a detector."""

    name: str

    def detect(self, frame: np.ndarray) -> list[Detection]: ...


class YoloDetector:
    def __init__(self, model_name: str) -> None:
        self.name = model_name
        self._model = None
        self._lock = threading.Lock()  # one inference at a time per model

    def detect(self, frame: np.ndarray) -> list[Detection]:
        with self._lock:
            if self._model is None:
                # Imported here so the app (and tests) start without loading PyTorch.
                from ultralytics import YOLO

                self._model = YOLO(self.name)  # downloads the weights on first use

            result = self._model(frame, verbose=False)[0]
            return [
                Detection(
                    label=result.names[int(box.cls)],
                    confidence=float(box.conf),
                    bbox=tuple(float(v) for v in box.xyxy[0].tolist()),
                )
                for box in result.boxes
            ]


@lru_cache
def get_detector() -> ObjectDetector:
    """One shared detector: loading a model is slow, so we only do it once."""
    return YoloDetector(get_settings().yolo_model)