from fastapi import APIRouter, Depends, Query

from app.core.config import Settings, get_settings
from app.schemas.objects import ObjectDetectionResponse
from app.services.detector import ObjectDetector, get_detector
from app.services.object_detection import (
    DEFAULT_MIN_CONFIDENCE,
    DEFAULT_SAMPLE_FPS,
    detect_objects,
    load_detections,
)
from app.services.video_storage import find_video_path

router = APIRouter(prefix="/videos", tags=["Objects"])


@router.post("/{video_id}/detect-objects", response_model=ObjectDetectionResponse, status_code=201)
def run_object_detection(
    video_id: str,
    sample_fps: float = Query(
        DEFAULT_SAMPLE_FPS, gt=0, le=5, description="Frames checked per second"
    ),
    min_confidence: float = Query(DEFAULT_MIN_CONFIDENCE, ge=0, le=1),
    settings: Settings = Depends(get_settings),
    detector: ObjectDetector = Depends(get_detector),
) -> ObjectDetectionResponse:
    path = find_video_path(video_id, settings)
    return detect_objects(video_id, path, settings, detector, sample_fps, min_confidence)


@router.get("/{video_id}/objects", response_model=ObjectDetectionResponse)
def get_objects(
    video_id: str,
    settings: Settings = Depends(get_settings),
) -> ObjectDetectionResponse:
    find_video_path(video_id, settings)
    return load_detections(video_id, settings)