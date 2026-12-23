from pydantic import BaseModel


class Scene(BaseModel):
    scene_index: int
    start_seconds: float
    end_seconds: float
    duration_seconds: float


class SceneDetectionResponse(BaseModel):
    video_id: str
    scene_count: int
    threshold: float
    sample_fps: float
    scenes: list[Scene]