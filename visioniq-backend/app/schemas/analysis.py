from pydantic import BaseModel

from app.schemas.frames import FramesResponse
from app.schemas.metadata import VideoMetadata
from app.schemas.scenes import SceneDetectionResponse
from app.schemas.thumbnail import ThumbnailResponse


class VideoAnalysis(BaseModel):
    video_id: str
    metadata: VideoMetadata
    thumbnail: ThumbnailResponse
    frames: FramesResponse
    scenes: SceneDetectionResponse | None = None  # optional: older saved analyses lack it
    analysis_seconds: float