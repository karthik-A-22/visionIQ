from app.schemas.objects import ObjectEvent
from app.schemas.scenes import Scene
from app.services.query_parser import ParsedQuery
from app.services.search_logic import find_scene_index, search_events


def event(label, start, end, confidence=0.9):
    return ObjectEvent(
        label=label, start_seconds=start, end_seconds=end,
        duration_seconds=end - start, sightings=2, max_confidence=confidence,
    )  # fmt: skip


def scene(index, start, end):
    return Scene(
        scene_index=index, start_seconds=start, end_seconds=end, duration_seconds=end - start
    )


SCENES = [scene(0, 0, 10), scene(1, 10, 20), scene(2, 20, 30)]


def test_find_scene_index():
    starts = [0, 10, 20]
    assert find_scene_index(starts, 0) == 0
    assert find_scene_index(starts, 9.9) == 0
    assert find_scene_index(starts, 10) == 1
    assert find_scene_index(starts, 99) == 2


def test_filters_by_label_and_sorts_by_time():
    events = [event("dog", 25, 28), event("person", 12, 15), event("person", 1, 3)]
    results = search_events(events, SCENES, ParsedQuery(labels=["person"]))

    assert [r.timestamp_seconds for r in results] == [1, 12]
    assert [r.scene_index for r in results] == [0, 1]


def test_end_moment_uses_end_time():
    results = search_events([event("person", 12, 15)], SCENES, ParsedQuery(["person"], "end"))

    assert results[0].timestamp_seconds == 15
    assert results[0].description == "person last seen at 0:15"


def test_description_for_start_moment():
    results = search_events([event("car", 65, 70)], None, ParsedQuery(["car"]))

    assert results[0].description == "car appears at 1:05, visible until 1:10"
    assert results[0].scene_index is None  # no scenes were given


def test_no_matching_label():
    assert search_events([event("dog", 1, 2)], SCENES, ParsedQuery(["cat"])) == []