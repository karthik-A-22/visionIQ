from pathlib import Path

import cv2
import numpy as np

from app.core.exceptions import InvalidVideoFile
from app.schemas.scenes import SceneDetectionResponse
from app.services.image_utils import resize_to_width
from app.services.scene_logic import build_scenes, find_cuts

DEFAULT_THRESHOLD = 0.5
DEFAULT_MIN_SCENE_SECONDS = 1.0
DEFAULT_SAMPLE_FPS = 2.0
HISTOGRAM_FRAME_WIDTH = 160  # compare tiny frames: faster, and ignores fine detail


def _color_histogram(frame: np.ndarray) -> np.ndarray:
    """Summarize a frame as 'how much of each colour does it contain'."""
    small = resize_to_width(frame, HISTOGRAM_FRAME_WIDTH)
    hsv = cv2.cvtColor(small, cv2.COLOR_BGR2HSV)
    hist = cv2.calcHist([hsv], [0, 1, 2], None, [8, 4, 8], [0, 180, 0, 256, 0, 256])
    return cv2.normalize(hist, hist, 1.0, 0.0, cv2.NORM_L1)  # make it sum to 1


def detect_scenes(
    video_id: str,
    video_path: Path,
    threshold: float = DEFAULT_THRESHOLD,
    min_scene_seconds: float = DEFAULT_MIN_SCENE_SECONDS,
    sample_fps: float = DEFAULT_SAMPLE_FPS,
) -> SceneDetectionResponse:
    capture = cv2.VideoCapture(str(video_path))
    distances: list[tuple[float, float]] = []
    try:
        if not capture.isOpened():
            raise InvalidVideoFile("OpenCV could not open this video.")

        fps = capture.get(cv2.CAP_PROP_FPS)
        frame_count = int(capture.get(cv2.CAP_PROP_FRAME_COUNT))
        if fps <= 0 or frame_count <= 0:
            raise InvalidVideoFile("Video has no readable frames.")
        duration = frame_count / fps

        step = max(1, round(fps / sample_fps))  # look at every `step`-th frame
        previous = None  # the "window": only the last sampled frame's histogram

        for index in range(frame_count):
            if not capture.grab():
                break
            if index % step != 0:
                continue
            success, frame = capture.retrieve()
            if not success:
                continue

            current = _color_histogram(frame)
            if previous is not None:
                distance = cv2.compareHist(previous, current, cv2.HISTCMP_BHATTACHARYYA)
                distances.append((index / fps, float(distance)))
            previous = current
    finally:
        capture.release()

    cuts = find_cuts(distances, threshold, min_scene_seconds)
    scenes = build_scenes(cuts, duration)
    return SceneDetectionResponse(
        video_id=video_id,
        scene_count=len(scenes),
        threshold=threshold,
        sample_fps=sample_fps,
        scenes=scenes,
    )