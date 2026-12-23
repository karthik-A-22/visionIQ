from fastapi import APIRouter, Depends, Query

from app.core.config import Settings, get_settings
from app.schemas.search import SearchResponse
from app.services.search import search_video
from app.services.video_storage import find_video_path

router = APIRouter(prefix="/videos", tags=["Search"])


@router.get("/{video_id}/search", response_model=SearchResponse)
def search(
    video_id: str,
    q: str = Query(..., min_length=1, max_length=200, description="e.g. when does a person enter?"),
    limit: int = Query(20, ge=1, le=100),
    settings: Settings = Depends(get_settings),
) -> SearchResponse:
    find_video_path(video_id, settings)
    return search_video(video_id, q, limit, settings)