from pydantic import BaseModel


class SearchResult(BaseModel):
    label: str
    start_seconds: float
    end_seconds: float
    timestamp_seconds: float  # the moment that matches the question
    timestamp_formatted: str
    max_confidence: float
    scene_index: int | None  # None if the video has not been analyzed yet
    description: str


class SearchResponse(BaseModel):
    video_id: str
    query: str
    labels: list[str]
    moment: str
    ignored_terms: list[str]
    total_matches: int
    results: list[SearchResult]
    message: str | None = None