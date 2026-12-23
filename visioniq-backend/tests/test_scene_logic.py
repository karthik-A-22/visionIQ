from app.services.scene_logic import build_scenes, find_cuts


def test_finds_cuts_above_threshold():
    distances = [(0.5, 0.1), (1.0, 0.9), (1.5, 0.1), (2.0, 0.8)]
    assert find_cuts(distances, threshold=0.5, min_scene_seconds=0.0) == [1.0, 2.0]


def test_ignores_cuts_that_make_scenes_too_short():
    distances = [(2.0, 0.9), (2.5, 0.9), (4.0, 0.9)]
    assert find_cuts(distances, threshold=0.5, min_scene_seconds=1.0) == [2.0, 4.0]


def test_no_cuts_when_everything_is_similar():
    distances = [(0.5, 0.1), (1.0, 0.2), (1.5, 0.05)]
    assert find_cuts(distances, threshold=0.5, min_scene_seconds=1.0) == []


def test_build_scenes_from_cuts():
    scenes = build_scenes([2.0, 4.0], duration=6.0)

    assert [(s.start_seconds, s.end_seconds) for s in scenes] == [(0, 2), (2, 4), (4, 6)]
    assert [s.scene_index for s in scenes] == [0, 1, 2]


def test_no_cuts_means_one_scene():
    scenes = build_scenes([], duration=6.0)

    assert len(scenes) == 1
    assert scenes[0].duration_seconds == 6.0