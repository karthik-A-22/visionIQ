import pytest
from fastapi.testclient import TestClient

from app.core.config import Settings, get_settings
from app.main import app
from tests.helpers import make_video

VIDEO_ID = "9" * 32
BASE = "/api/v1/videos"


@pytest.fixture
def client(tmp_path):
    uploads = tmp_path / "uploads"
    uploads.mkdir()
    make_video(uploads / f"{VIDEO_ID}.mp4", width=640, height=480, fps=10, seconds=2)
    settings = Settings(
        upload_dir=uploads,
        thumbnail_dir=tmp_path / "thumbs",
        frames_dir=tmp_path / "frames",
        analysis_dir=tmp_path / "analysis",
    )
    app.dependency_overrides[get_settings] = lambda: settings
    yield TestClient(app)
    app.dependency_overrides.clear()


def test_analyze_returns_everything(client):
    response = client.post(f"{BASE}/{VIDEO_ID}/analyze")

    assert response.status_code == 201
    body = response.json()
    assert body["metadata"]["resolution"] == "640x480"
    assert body["metadata"]["duration_seconds"] == 2.0
    assert body["thumbnail"]["width"] == 320
    assert body["frames"]["count"] == 5
    assert body["analysis_seconds"] >= 0
    assert body["scenes"]["scene_count"] >= 1


def test_frame_count_parameter(client):
    response = client.post(f"{BASE}/{VIDEO_ID}/analyze", params={"frame_count": 3})
    assert response.json()["frames"]["count"] == 3


def test_analysis_is_saved_and_can_be_fetched(client):
    posted = client.post(f"{BASE}/{VIDEO_ID}/analyze").json()
    fetched = client.get(f"{BASE}/{VIDEO_ID}/analysis")

    assert fetched.status_code == 200
    assert fetched.json() == posted


def test_get_before_analyze_returns_404(client):
    assert client.get(f"{BASE}/{VIDEO_ID}/analysis").status_code == 404


def test_unknown_video_returns_404(client):
    assert client.post(f"{BASE}/{'8' * 32}/analyze").status_code == 404


def test_full_flow_upload_analyze_view(client, tmp_path):
    """Upload a real video through the API, then analyze it and fetch its images."""
    source = tmp_path / "source.mp4"
    make_video(source, fps=10, seconds=2)

    upload = client.post(
        f"{BASE}/upload", files={"file": ("clip.mp4", source.read_bytes(), "video/mp4")}
    )
    assert upload.status_code == 201
    new_id = upload.json()["video_id"]

    analysis = client.post(f"{BASE}/{new_id}/analyze")
    assert analysis.status_code == 201

    first_frame_url = analysis.json()["frames"]["frames"][0]["url"]
    assert client.get(first_frame_url).status_code == 200
    assert client.get(analysis.json()["thumbnail"]["url"]).status_code == 200