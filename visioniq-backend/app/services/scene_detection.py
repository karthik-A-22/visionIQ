from pathlib import Path

import cv2
import numpy as np

from app.schemas.scenes import SceneDetectionResponse
from app.services.image_utils import resize_to_width
from app.services.scene_logic import build_scenes, find_cuts
from app.services.video_reader import VideoReader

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
    distances: list[tuple[float, float]] = []

    with VideoReader(video_path) as video:
        duration = video.duration
        previous = None  # the "window": only the last sampled frame's histogram

        for sample in video.sample(sample_fps):
            current = _color_histogram(sample.frame)
            if previous is not None:
                distance = cv2.compareHist(previous, current, cv2.HISTCMP_BHATTACHARYYA)
                distances.append((sample.timestamp, float(distance)))
            previous = current

    cuts = find_cuts(distances, threshold, min_scene_seconds)
    scenes = build_scenes(cuts, duration)
    return SceneDetectionResponse(
        video_id=video_id,
        scene_count=len(scenes),
        threshold=threshold,
        sample_fps=sample_fps,
        scenes=scenes,
    )