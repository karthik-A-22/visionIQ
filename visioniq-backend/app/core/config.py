from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """App settings. Values in .env override these defaults."""

    app_name: str = "VisionIQ API"
    app_version: str = "0.1.0"
    cors_origins: list[str] = ["http://localhost:5173"]

    # Video upload
    upload_dir: Path = Path("storage/uploads")
    max_upload_mb: int = 500
    allowed_extensions: set[str] = {".mp4", ".mov", ".avi", ".mkv", ".webm"}

    # Thumbnails
    thumbnail_dir: Path = Path("storage/thumbnails")
    thumbnail_width: int = 320

    # Frame extraction
    frames_dir: Path = Path("storage/frames")
    frame_width: int = 640
    max_frames_per_request: int = 100

    # Analysis results
    analysis_dir: Path = Path("storage/analysis")

    # Object detection
    yolo_model: str = "yolo11n.pt"  # "n" = nano: smallest and fastest
    detections_dir: Path = Path("storage/detections")

    @property
    def max_upload_bytes(self) -> int:
        return self.max_upload_mb * 1024 * 1024

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


@lru_cache
def get_settings() -> Settings:
    return Settings()
