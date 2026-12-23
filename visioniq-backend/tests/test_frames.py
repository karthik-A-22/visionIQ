import cv2
import pytest
from fastapi.testclient import TestClient

from app.core.config import Settings, get_settings
from app.main import app
from tests.helpers import make_video

VIDEO_ID = "f" * 32
URL = f"/api/v1/videos/{VIDEO_ID}/frames"


@pytest.fixture
def client(tmp_path):
    uploads = tmp_path / "uploads"
    uploads.mkdir()
    # 10 fps, 2 seconds = 20 frames. Frame i has brightness i * 5.
    make_video(uploads / f"{VIDEO_ID}.mp4", fps=10, seconds=2)
    settings = Settings(
        upload_dir=uploads, frames_dir=tmp_path / "frames", max_frames_per_request=10
    )
    app.dependency_overrides[get_settings] = lambda: settings
    yield TestClient(app)
    app.dependency_overrides.clear()


def indexes(response):
    return [f["frame_index"] for f in response.json()["frames"]]


def test_default_is_five_frames(client):
    response = client.post(URL)
    assert response.status_code == 201
    assert response.json()["count"] == 5


def test_evenly_spaced_count(client):
    # duration 2s, 4 frames -> t = 0.25, 0.75, 1.25, 1.75 -> frames 2, 7, 12, 17
    assert indexes(client.post(URL, params={"count": 4})) == [2, 7, 12, 17]


def test_interval(client):
    # every 0.5s -> t = 0, 0.5, 1.0, 1.5 -> frames 0, 5, 10, 15
    assert indexes(client.post(URL, params={"interval": 0.5})) == [0, 5, 10, 15]


def test_frames_come_from_the_right_place(client, tmp_path):
    client.post(URL, params={"count": 4})
    # frame 12 has brightness about 60
    image = cv2.imread(str(tmp_path / "frames" / VIDEO_ID / "frame_000012.jpg"))
    assert abs(image.mean() - 60) < 10


def test_count_and_interval_together_rejected(client):
    assert client.post(URL, params={"count": 3, "interval": 1}).status_code == 400


def test_too_many_frames_rejected(client):
    assert client.post(URL, params={"count": 50}).status_code == 400
    assert client.post(URL, params={"interval": 0.01}).status_code == 400


def test_invalid_values_rejected(client):
    assert client.post(URL, params={"count": 0}).status_code == 422
    assert client.post(URL, params={"interval": -1}).status_code == 422


def test_get_frame_returns_jpeg(client):
    client.post(URL, params={"count": 4})
    response = client.get(f"{URL}/7")
    assert response.status_code == 200
    assert response.headers["content-type"] == "image/jpeg"


def test_running_again_replaces_old_frames(client):
    client.post(URL, params={"count": 4})
    client.post(URL, params={"count": 2})
    assert client.get(f"{URL}/17").status_code == 404


def test_unknown_frame_returns_404(client):
    assert client.get(f"{URL}/3").status_code == 404