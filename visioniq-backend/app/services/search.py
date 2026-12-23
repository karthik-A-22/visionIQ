from app.core.config import Settings
from app.core.exceptions import VideoNotFound
from app.schemas.scenes import Scene
from app.schemas.search import SearchResponse
from app.services.analysis import load_analysis
from app.services.object_detection import load_detections
from app.services.query_parser import COCO_LABELS, parse_query
from app.services.search_logic import search_events


def _load_scenes_if_available(video_id: str, settings: Settings) -> list[Scene] | None:
    try:
        analysis = load_analysis(video_id, settings)
    except VideoNotFound:
        return None  # scene numbers are a bonus, not required
    return analysis.scenes.scenes if analysis.scenes else None


def search_video(video_id: str, query: str, limit: int, settings: Settings) -> SearchResponse:
    parsed = parse_query(query)
    detections = load_detections(video_id, settings)  # 404 if detection was never run
    scenes = _load_scenes_if_available(video_id, settings)

    matches = search_events(detections.events, scenes, parsed) if parsed.labels else []

    notes: list[str] = []
    if not parsed.labels:
        examples = ", ".join(COCO_LABELS[:8])
        notes.append(
            f"I couldn't find an object I know in your question. Try words like: {examples}."
        )
    elif not matches:
        notes.append(f"No {', '.join(parsed.labels)} found in this video.")
    if parsed.ignored_terms:
        words = ", ".join(parsed.ignored_terms)
        notes.append(
            f"Ignored (not searchable yet): {words}. Colours and actions need AI image search."
        )

    return SearchResponse(
        video_id=video_id,
        query=query,
        labels=parsed.labels,
        moment=parsed.moment,
        ignored_terms=parsed.ignored_terms,
        total_matches=len(matches),
        results=matches[:limit],
        message=" ".join(notes) or None,
    )