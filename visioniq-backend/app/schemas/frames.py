from pydantic import BaseModel


class FrameInfo(BaseModel):
    frame_index: int
    timestamp_seconds: float
    url: str


class FramesResponse(BaseModel):
    video_id: str
    count: int
    frames: list[FrameInfo]