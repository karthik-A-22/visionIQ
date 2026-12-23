from app.services.event_logic import Sighting, merge_sightings


def seen(label, *times, confidence=0.9):
    return [Sighting(label, t, confidence) for t in times]


def test_merges_close_sightings_and_splits_far_ones():
    events = merge_sightings(seen("person", 10, 11, 12, 20, 21), max_gap_seconds=2.5)

    assert [(e.start_seconds, e.end_seconds) for e in events] == [(10, 12), (20, 21)]
    assert [e.sightings for e in events] == [3, 2]


def test_tolerates_one_missed_frame():
    events = merge_sightings(seen("dog", 1, 2, 4, 5), max_gap_seconds=2.5)  # frame at 3 missed
    assert len(events) == 1


def test_labels_are_kept_separate():
    events = merge_sightings(seen("person", 1, 2) + seen("car", 1, 2), max_gap_seconds=2.5)
    assert sorted(e.label for e in events) == ["car", "person"]


def test_unsorted_input_and_max_confidence():
    sightings = [Sighting("cat", 3, 0.5), Sighting("cat", 1, 0.9), Sighting("cat", 2, 0.6)]
    event = merge_sightings(sightings, max_gap_seconds=2.5)[0]

    assert (event.start_seconds, event.end_seconds) == (1, 3)
    assert event.max_confidence == 0.9


def test_empty_input():
    assert merge_sightings([], max_gap_seconds=2.5) == []