from fastapi import APIRouter, Depends, Query, UploadFile
from fastapi.responses import FileResponse

from app.core.config import Settings, get_settings
from app.schemas.analysis import VideoAnalysis
from app.schemas.frames import FramesResponse
from app.schemas.metadata import VideoMetadata
from app.schemas.scenes import SceneDetectionResponse
from app.schemas.thumbnail import ThumbnailResponse
from app.schemas.video import VideoUploadResponse
from app.services.analysis import analyze_video, load_analysis
from app.services.frame_extractor import extract_frames, require_frame
from app.services.scene_detection import (
    DEFAULT_MIN_SCENE_SECONDS,
    DEFAULT_SAMPLE_FPS,
    DEFAULT_THRESHOLD,
    detect_scenes,
)
from app.services.thumbnail import generate_thumbnail, require_thumbnail
from app.services.video_metadata import extract_metadata
from app.services.video_storage import find_video_path, save_upload

router = APIRouter(prefix="/videos", tags=["Videos"])


@router.post("/upload", response_model=VideoUploadResponse, status_code=201)
async def upload_video(
    file: UploadFile,
    settings: Settings = Depends(get_settings),
) -> VideoUploadResponse:
    stored = await save_upload(file, settings)
    return VideoUploadResponse(
        video_id=stored.video_id,
        filename=stored.original_filename,
        size_bytes=stored.size_bytes,
    )

@router.get("/{video_id}/metadata", response_model=VideoMetadata)
def get_video_metadata(
    video_id: str,
    settings: Settings = Depends(get_settings),
) -> VideoMetadata:
    path = find_video_path(video_id, settings)
    return extract_metadata(video_id, path)

@router.post("/{video_id}/thumbnail", response_model=ThumbnailResponse, status_code=201)
def create_thumbnail(
    video_id: str,
    timestamp: float | None = None,
    settings: Settings = Depends(get_settings),
) -> ThumbnailResponse:
    path = find_video_path(video_id, settings)
    return generate_thumbnail(video_id, path, settings, timestamp)

@router.get("/{video_id}/thumbnail")
def get_thumbnail(
    video_id: str,
    settings: Settings = Depends(get_settings),
) -> FileResponse:
    find_video_path(video_id, settings)  # validates the id and that the video exists
    return FileResponse(require_thumbnail(video_id, settings), media_type="image/jpeg")

@router.post("/{video_id}/frames", response_model=FramesResponse, status_code=201)
def create_frames(
    video_id: str,
    count: int | None = Query(None, ge=1, description="Number of evenly spaced frames"),
    interval: float | None = Query(None, gt=0, description="One frame every N seconds"),
    settings: Settings = Depends(get_settings),
) -> FramesResponse:
    path = find_video_path(video_id, settings)
    return extract_frames(video_id, path, settings, count, interval)

@router.get("/{video_id}/frames/{frame_index}")
def get_frame(
    video_id: str,
    frame_index: int,
    settings: Settings = Depends(get_settings),
) -> FileResponse:
    find_video_path(video_id, settings)
    return FileResponse(require_frame(video_id, frame_index, settings), media_type="image/jpeg")

@router.post("/{video_id}/analyze", response_model=VideoAnalysis, status_code=201)
def analyze(
    video_id: str,
    frame_count: int = Query(5, ge=1, description="Number of evenly spaced frames to extract"),
    settings: Settings = Depends(get_settings),
) -> VideoAnalysis:
    path = find_video_path(video_id, settings)
    return analyze_video(video_id, path, settings, frame_count)


@router.get("/{video_id}/analysis", response_model=VideoAnalysis)
def get_analysis(
    video_id: str,
    settings: Settings = Depends(get_settings),
) -> VideoAnalysis:
    find_video_path(video_id, settings)
    return load_analysis(video_id, settings)

@router.get("/{video_id}/scenes", response_model=SceneDetectionResponse)
def get_scenes(
    video_id: str,
    threshold: float = Query(DEFAULT_THRESHOLD, gt=0, le=1, description="Higher = fewer scenes"),
    min_scene_seconds: float = Query(DEFAULT_MIN_SCENE_SECONDS, ge=0),
    sample_fps: float = Query(
        DEFAULT_SAMPLE_FPS, gt=0, le=10, description="Frames checked per second"
    ),
    settings: Settings = Depends(get_settings),
) -> SceneDetectionResponse:
    path = find_video_path(video_id, settings)
    return detect_scenes(video_id, path, threshold, min_scene_seconds, sample_fps)