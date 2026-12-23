from collections import defaultdict
from dataclasses import dataclass

from app.schemas.objects import ObjectEvent


@dataclass
class Sighting:
    """One object seen in one sampled frame."""

    label: str
    timestamp: float
    confidence: float


def merge_sightings(sightings: list[Sighting], max_gap_seconds: float) -> list[ObjectEvent]:
    """Interval merging: turn many single-frame sightings into events.

    "person" seen at 10, 11, 12, 20, 21 (gap tolerance 2.5s)
        -> person 10-12, person 20-21
    """
    by_label: dict[str, list[Sighting]] = defaultdict(list)
    for sighting in sightings:
        by_label[sighting.label].append(sighting)

    events: list[ObjectEvent] = []
    for label, items in by_label.items():
        items.sort(key=lambda s: s.timestamp)
        group = [items[0]]
        for sighting in items[1:]:
            if sighting.timestamp - group[-1].timestamp <= max_gap_seconds:
                group.append(sighting)  # close enough: same event
            else:
                events.append(_to_event(label, group))
                group = [sighting]  # too far: start a new event
        events.append(_to_event(label, group))

    return sorted(events, key=lambda e: (e.start_seconds, e.label))


def _to_event(label: str, group: list[Sighting]) -> ObjectEvent:
    start, end = group[0].timestamp, group[-1].timestamp
    return ObjectEvent(
        label=label,
        start_seconds=round(start, 2),
        end_seconds=round(end, 2),
        duration_seconds=round(end - start, 2),
        sightings=len(group),
        max_confidence=round(max(s.confidence for s in group), 3),
    )