import time
from pathlib import Path

from app.core.config import Settings
from app.core.exceptions import VideoNotFound
from app.schemas.objects import ObjectDetectionResponse
from app.services.detector import ObjectDetector
from app.services.event_logic import Sighting, merge_sightings
from app.services.video_reader import VideoReader

DEFAULT_SAMPLE_FPS = 1.0
DEFAULT_MIN_CONFIDENCE = 0.4


def _detections_path(video_id: str, settings: Settings) -> Path:
    return settings.detections_dir / f"{video_id}.json"


def detect_objects(
    video_id: str,
    video_path: Path,
    settings: Settings,
    detector: ObjectDetector,
    sample_fps: float = DEFAULT_SAMPLE_FPS,
    min_confidence: float = DEFAULT_MIN_CONFIDENCE,
) -> ObjectDetectionResponse:
    started = time.perf_counter()
    sightings: list[Sighting] = []
    frames_analyzed = 0

    with VideoReader(video_path) as video:
        for sample in video.sample(sample_fps):
            frames_analyzed += 1
            for detection in detector.detect(sample.frame):
                if detection.confidence >= min_confidence:
                    sightings.append(
                        Sighting(detection.label, sample.timestamp, detection.confidence)
                    )

    # Tolerate one missed frame: with 1 sample per second, gaps up to 2.5s still merge.
    merge_gap = round(2.5 / sample_fps, 2)
    events = merge_sightings(sightings, merge_gap)

    summary: dict[str, int] = {}
    for event in events:
        summary[event.label] = summary.get(event.label, 0) + 1

    result = ObjectDetectionResponse(
        video_id=video_id,
        model=detector.name,
        sample_fps=sample_fps,
        min_confidence=min_confidence,
        merge_gap_seconds=merge_gap,
        frames_analyzed=frames_analyzed,
        event_count=len(events),
        summary=summary,
        events=events,
        detection_seconds=round(time.perf_counter() - started, 3),
    )

    settings.detections_dir.mkdir(parents=True, exist_ok=True)
    _detections_path(video_id, settings).write_text(result.model_dump_json(indent=2))
    return result


def load_detections(video_id: str, settings: Settings) -> ObjectDetectionResponse:
    path = _detections_path(video_id, settings)
    if not path.exists():
        raise VideoNotFound("No object detection yet. Call POST /detect-objects first.")
    return ObjectDetectionResponse.model_validate_json(path.read_text())