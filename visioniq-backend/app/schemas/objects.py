from pydantic import BaseModel


class ObjectEvent(BaseModel):
    label: str
    start_seconds: float
    end_seconds: float
    duration_seconds: float
    sightings: int
    max_confidence: float


class ObjectDetectionResponse(BaseModel):
    video_id: str
    model: str
    sample_fps: float
    min_confidence: float
    merge_gap_seconds: float
    frames_analyzed: int
    event_count: int
    summary: dict[str, int]  # label -> number of events
    events: list[ObjectEvent]
    detection_seconds: float