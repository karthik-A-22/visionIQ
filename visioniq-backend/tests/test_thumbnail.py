import cv2
import pytest
from fastapi.testclient import TestClient

from app.core.config import Settings, get_settings
from app.main import app
from tests.helpers import make_video

VIDEO_ID = "d" * 32
URL = f"/api/v1/videos/{VIDEO_ID}/thumbnail"


@pytest.fixture
def client(tmp_path):
    uploads = tmp_path / "uploads"
    uploads.mkdir()
    make_video(uploads / f"{VIDEO_ID}.mp4", width=640, height=480, fps=10, seconds=2)
    settings = Settings(upload_dir=uploads, thumbnail_dir=tmp_path / "thumbs")
    app.dependency_overrides[get_settings] = lambda: settings
    yield TestClient(app)
    app.dependency_overrides.clear()


def test_creates_resized_thumbnail(client):
    response = client.post(URL)

    assert response.status_code == 201
    body = response.json()
    assert body["width"] == 320          # shrunk from 640
    assert body["height"] == 240         # aspect ratio kept
    assert body["frame_index"] == 2      # 10% of 20 frames


def test_thumbnail_comes_from_requested_timestamp(client, tmp_path):
    # make_video: frame i has brightness i * 5, so frame 10 (t=1.0s) is about 50
    client.post(URL, params={"timestamp": 1.0})

    image = cv2.imread(str(tmp_path / "thumbs" / f"{VIDEO_ID}.jpg"))
    assert image.shape == (240, 320, 3)
    assert abs(image.mean() - 50) < 10


def test_timestamp_out_of_range(client):
    assert client.post(URL, params={"timestamp": 999}).status_code == 400
    assert client.post(URL, params={"timestamp": -1}).status_code == 400


def test_get_before_generating_returns_404(client):
    assert client.get(URL).status_code == 404


def test_get_returns_jpeg(client):
    client.post(URL)
    response = client.get(URL)

    assert response.status_code == 200
    assert response.headers["content-type"] == "image/jpeg"


def test_unknown_video_returns_404(client):
    assert client.post(f"/api/v1/videos/{'e' * 32}/thumbnail").status_code == 404