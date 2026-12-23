import pytest
from fastapi.testclient import TestClient

from app.core.config import Settings, get_settings
from app.main import app

URL = "/api/v1/videos/upload"
FAKE_MP4 = b"\x00\x00\x00\x18ftypmp42" + b"\x00" * 100


@pytest.fixture
def client(tmp_path):
    """Test client that saves uploads into a temp folder with a 1 MB limit."""
    app.dependency_overrides[get_settings] = lambda: Settings(upload_dir=tmp_path, max_upload_mb=1)
    yield TestClient(app)
    app.dependency_overrides.clear()


def upload(client, name, content, content_type="video/mp4"):
    return client.post(URL, files={"file": (name, content, content_type)})


def test_valid_upload(client, tmp_path):
    response = upload(client, "demo.mp4", FAKE_MP4)

    assert response.status_code == 201
    body = response.json()
    assert body["filename"] == "demo.mp4"
    assert body["size_bytes"] == len(FAKE_MP4)
    assert (tmp_path / f"{body['video_id']}.mp4").exists()


def test_rejects_wrong_extension(client):
    response = upload(client, "notes.txt", b"hello", "text/plain")
    assert response.status_code == 415


def test_rejects_fake_video(client):
    response = upload(client, "fake.mp4", b"this is just text, not a video")
    assert response.status_code == 400


def test_rejects_empty_file(client):
    response = upload(client, "empty.mp4", b"")
    assert response.status_code == 400


def test_rejects_too_large_and_cleans_up(client, tmp_path):
    big = FAKE_MP4 + b"\x00" * (1024 * 1024)
    response = upload(client, "big.mp4", big)

    assert response.status_code == 413
    assert list(tmp_path.iterdir()) == []
