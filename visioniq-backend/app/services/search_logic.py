from bisect import bisect_right

from app.schemas.objects import ObjectEvent
from app.schemas.scenes import Scene
from app.schemas.search import SearchResult
from app.services.query_parser import ParsedQuery
from app.services.time_format import format_timestamp


def find_scene_index(scene_starts: list[float], timestamp: float) -> int:
    """Binary search: which scene contains this time? O(log n)."""
    return max(bisect_right(scene_starts, timestamp) - 1, 0)


def search_events(
    events: list[ObjectEvent],
    scenes: list[Scene] | None,
    parsed: ParsedQuery,
) -> list[SearchResult]:
    wanted = set(parsed.labels)
    scene_starts = [scene.start_seconds for scene in scenes] if scenes else []

    results: list[SearchResult] = []
    for event in events:
        if event.label not in wanted:
            continue

        timestamp = event.end_seconds if parsed.moment == "end" else event.start_seconds
        start, end = format_timestamp(event.start_seconds), format_timestamp(event.end_seconds)
        if parsed.moment == "end":
            description = f"{event.label} last seen at {end}"
        elif event.start_seconds == event.end_seconds:
            description = f"{event.label} seen at {start}"
        else:
            description = f"{event.label} appears at {start}, visible until {end}"

        results.append(
            SearchResult(
                label=event.label,
                start_seconds=event.start_seconds,
                end_seconds=event.end_seconds,
                timestamp_seconds=timestamp,
                timestamp_formatted=format_timestamp(timestamp),
                max_confidence=event.max_confidence,
                scene_index=find_scene_index(scene_starts, timestamp) if scene_starts else None,
                description=description,
            )
        )

    results.sort(key=lambda r: r.timestamp_seconds)
    return results