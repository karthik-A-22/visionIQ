from pydantic import BaseModel


class ThumbnailResponse(BaseModel):
    video_id: str
    timestamp_seconds: float
    frame_index: int
    width: int
    height: int
    url: str