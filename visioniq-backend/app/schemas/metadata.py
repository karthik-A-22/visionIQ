from pydantic import BaseModel


class VideoMetadata(BaseModel):
    video_id: str
    width: int
    height: int
    resolution: str
    fps: float
    frame_count: int
    duration_seconds: float
    codec: str
    format: str
    size_bytes: int