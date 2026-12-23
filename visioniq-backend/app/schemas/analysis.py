from pydantic import BaseModel

from app.schemas.frames import FramesResponse
from app.schemas.metadata import VideoMetadata
from app.schemas.thumbnail import ThumbnailResponse


class VideoAnalysis(BaseModel):
    video_id: str
    metadata: VideoMetadata
    thumbnail: ThumbnailResponse
    frames: FramesResponse
    analysis_seconds: float