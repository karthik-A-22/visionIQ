import pytest
from fastapi.testclient import TestClient

from app.core.config import Settings, get_settings
from app.main import app
from tests.helpers import make_scene_video

RED, BLUE, GREEN = (0, 0, 255), (255, 0, 0), (0, 255, 0)  # OpenCV uses BGR order
VIDEO_ID = "7" * 32
URL = f"/api/v1/videos/{VIDEO_ID}/scenes"


@pytest.fixture
def uploads(tmp_path):
    folder = tmp_path / "uploads"
    folder.mkdir()
    app.dependency_overrides[get_settings] = lambda: Settings(upload_dir=folder)
    yield folder
    app.dependency_overrides.clear()


def test_detects_three_scenes(uploads):
    make_scene_video(uploads / f"{VIDEO_ID}.mp4", [RED, BLUE, GREEN], seconds_per_scene=2)

    response = TestClient(app).get(URL)

    assert response.status_code == 200
    body = response.json()
    assert body["scene_count"] == 3
    starts = [scene["start_seconds"] for scene in body["scenes"]]
    assert starts[0] == 0
    assert starts[1] == pytest.approx(2.0, abs=0.5)
    assert starts[2] == pytest.approx(4.0, abs=0.5)
    assert body["scenes"][-1]["end_seconds"] == pytest.approx(6.0, abs=0.2)


def test_single_scene_video(uploads):
    make_scene_video(uploads / f"{VIDEO_ID}.mp4", [RED], seconds_per_scene=4)

    assert TestClient(app).get(URL).json()["scene_count"] == 1


def test_threshold_one_finds_no_cuts(uploads):
    make_scene_video(uploads / f"{VIDEO_ID}.mp4", [RED, BLUE], seconds_per_scene=2)

    # distances can never be greater than 1.0, so nothing counts as a cut
    assert TestClient(app).get(URL, params={"threshold": 1.0}).json()["scene_count"] == 1


def test_min_scene_length_merges_short_scenes(uploads):
    make_scene_video(uploads / f"{VIDEO_ID}.mp4", [RED, BLUE, GREEN], seconds_per_scene=2)

    # every scene is 2s long, so a 3s minimum blocks the second cut
    response = TestClient(app).get(URL, params={"min_scene_seconds": 3})
    assert response.json()["scene_count"] == 2


def test_invalid_parameters_rejected(uploads):
    make_scene_video(uploads / f"{VIDEO_ID}.mp4", [RED], seconds_per_scene=1)
    client = TestClient(app)

    assert client.get(URL, params={"threshold": 0}).status_code == 422
    assert client.get(URL, params={"threshold": 1.5}).status_code == 422
    assert client.get(URL, params={"sample_fps": 0}).status_code == 422


def test_unknown_video_returns_404(uploads):
    assert TestClient(app).get(f"/api/v1/videos/{'6' * 32}/scenes").status_code == 404