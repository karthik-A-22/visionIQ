import pytest

from app.core.exceptions import InvalidVideoFile
from app.services.video_reader import VideoReader
from tests.helpers import make_video


def test_reads_properties_and_samples_frames(tmp_path):
    path = tmp_path / "clip.mp4"
    make_video(path, fps=10, seconds=2)

    with VideoReader(path) as video:
        assert video.duration == 2.0
        samples = list(video.sample(sample_fps=2))

    assert [s.index for s in samples] == [0, 5, 10, 15]
    assert [s.timestamp for s in samples] == [0.0, 0.5, 1.0, 1.5]
    assert samples[0].frame.shape == (240, 320, 3)


def test_corrupt_file_raises(tmp_path):
    path = tmp_path / "bad.mp4"
    path.write_bytes(b"\x00\x00\x00\x18ftypmp42" + b"\x00" * 100)

    with pytest.raises(InvalidVideoFile), VideoReader(path):
        pass