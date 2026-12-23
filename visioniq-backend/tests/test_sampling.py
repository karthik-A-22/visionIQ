from app.services.sampling import evenly_spaced_timestamps, interval_timestamps


def test_evenly_spaced_uses_middle_of_each_segment():
    assert evenly_spaced_timestamps(10, 5) == [1.0, 3.0, 5.0, 7.0, 9.0]


def test_single_frame_is_the_middle():
    assert evenly_spaced_timestamps(10, 1) == [5.0]


def test_interval_starts_at_zero():
    assert interval_timestamps(3.5, 1) == [0, 1, 2, 3]


def test_interval_larger_than_video_gives_one_frame():
    assert interval_timestamps(2, 10) == [0]