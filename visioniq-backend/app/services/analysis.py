import time
from pathlib import Path

from app.core.config import Settings
from app.core.exceptions import VideoNotFound
from app.schemas.analysis import VideoAnalysis
from app.services.frame_extractor import extract_frames
from app.services.thumbnail import generate_thumbnail
from app.services.video_metadata import extract_metadata
from app.services.scene_detection import detect_scenes


def _analysis_path(video_id: str, settings: Settings) -> Path:
    return settings.analysis_dir / f"{video_id}.json"


def analyze_video(
    video_id: str,
    video_path: Path,
    settings: Settings,
    frame_count: int = 5,
) -> VideoAnalysis:
    """Run every Milestone 1 step and save the combined result."""
    started = time.perf_counter()

    metadata = extract_metadata(video_id, video_path)
    thumbnail = generate_thumbnail(video_id, video_path, settings)
    frames = extract_frames(video_id, video_path, settings, count=frame_count)
    scenes = detect_scenes(video_id, video_path)

    analysis = VideoAnalysis(
        video_id=video_id,
        metadata=metadata,
        thumbnail=thumbnail,
        frames=frames,
        scenes=scenes,
        analysis_seconds=round(time.perf_counter() - started, 3),
    )

    settings.analysis_dir.mkdir(parents=True, exist_ok=True)
    _analysis_path(video_id, settings).write_text(analysis.model_dump_json(indent=2))
    return analysis


def load_analysis(video_id: str, settings: Settings) -> VideoAnalysis:
    path = _analysis_path(video_id, settings)
    if not path.exists():
        raise VideoNotFound("This video has not been analyzed yet. Call POST /analyze first.")
    return VideoAnalysis.model_validate_json(path.read_text())