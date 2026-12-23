from collections.abc import Iterator
from pathlib import Path
from typing import NamedTuple

import cv2
import numpy as np

from app.core.exceptions import InvalidVideoFile


class SampledFrame(NamedTuple):
    index: int
    timestamp: float
    frame: np.ndarray


class VideoReader:
    """Opens a video, always closes it, and hands out sampled frames.

        with VideoReader(path) as video:
            for sample in video.sample(sample_fps=1):
                ...
    """

    def __init__(self, path: Path) -> None:
        self._path = path
        self._capture: cv2.VideoCapture | None = None
        self.fps = 0.0
        self.frame_count = 0
        self.duration = 0.0

    def __enter__(self) -> "VideoReader":
        capture = cv2.VideoCapture(str(self._path))
        if not capture.isOpened():
            capture.release()
            raise InvalidVideoFile("OpenCV could not open this video.")

        fps = capture.get(cv2.CAP_PROP_FPS)
        frame_count = int(capture.get(cv2.CAP_PROP_FRAME_COUNT))
        if fps <= 0 or frame_count <= 0:
            capture.release()
            raise InvalidVideoFile("Video has no readable frames.")

        self._capture = capture
        self.fps, self.frame_count = fps, frame_count
        self.duration = frame_count / fps
        return self

    def __exit__(self, exc_type, exc, traceback) -> bool:
        if self._capture is not None:
            self._capture.release()
        return False  # don't swallow exceptions

    def sample(self, sample_fps: float) -> Iterator[SampledFrame]:
        """Yield about `sample_fps` frames per second, reading the video once."""
        step = max(1, round(self.fps / sample_fps))
        for index in range(self.frame_count):
            if not self._capture.grab():
                break
            if index % step != 0:
                continue
            success, frame = self._capture.retrieve()
            if success:
                yield SampledFrame(index, index / self.fps, frame)