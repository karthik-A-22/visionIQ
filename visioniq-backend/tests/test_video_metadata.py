import pytest
from fastapi.testclient import TestClient

from app.core.config import Settings, get_settings
from app.main import app
from tests.helpers import make_video

FAKE_MP4 = b"\x00\x00\x00\x18ftypmp42" + b"\x00" * 100


@pytest.fixture
def client(tmp_path):
    app.dependency_overrides[get_settings] = lambda: Settings(upload_dir=tmp_path)
    yield TestClient(app)
    app.dependency_overrides.clear()


def test_metadata_of_real_video(client, tmp_path):
    video_id = "a" * 32
    make_video(tmp_path / f"{video_id}.mp4")

    response = client.get(f"/api/v1/videos/{video_id}/metadata")

    assert response.status_code == 200
    body = response.json()
    assert body["resolution"] == "320x240"
    assert body["fps"] == 10.0
    assert body["frame_count"] == 20
    assert body["duration_seconds"] == 2.0
    assert body["format"] == "mp4"


def test_unknown_video_returns_404(client):
    response = client.get(f"/api/v1/videos/{'b' * 32}/metadata")
    assert response.status_code == 404


def test_invalid_id_returns_404(client):
    response = client.get("/api/v1/videos/not-a-valid-id/metadata")
    assert response.status_code == 404


def test_fake_video_file_returns_400(client, tmp_path):
    video_id = "c" * 32
    (tmp_path / f"{video_id}.mp4").write_bytes(FAKE_MP4)

    response = client.get(f"/api/v1/videos/{video_id}/metadata")
    assert response.status_code == 400