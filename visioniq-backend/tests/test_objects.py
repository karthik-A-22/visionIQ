import pytest
from fastapi.testclient import TestClient

from app.core.config import Settings, get_settings
from app.main import app
from app.services.detector import Detection, get_detector
from tests.helpers import make_scene_video

DARK, BRIGHT = (0, 0, 0), (255, 255, 255)
VIDEO_ID = "5" * 32
BASE = f"/api/v1/videos/{VIDEO_ID}"


class FakeDetector:
    """Pretends a person (and a low-confidence dog) is visible whenever the frame is bright."""

    name = "fake-model"

    def detect(self, frame):
        if frame.mean() > 128:
            return [
                Detection("person", 0.9, (0, 0, 10, 10)),
                Detection("dog", 0.3, (0, 0, 10, 10)),
            ]
        return []


@pytest.fixture
def client(tmp_path):
    uploads = tmp_path / "uploads"
    uploads.mkdir()
    # dark 2s, bright 2s, dark 2s, bright 2s
    make_scene_video(uploads / f"{VIDEO_ID}.mp4", [DARK, BRIGHT, DARK, BRIGHT])
    settings = Settings(upload_dir=uploads, detections_dir=tmp_path / "detections")
    app.dependency_overrides[get_settings] = lambda: settings
    app.dependency_overrides[get_detector] = lambda: FakeDetector()
    yield TestClient(app)
    app.dependency_overrides.clear()


def test_finds_two_person_events(client):
    response = client.post(f"{BASE}/detect-objects", params={"sample_fps": 2})

    assert response.status_code == 201
    body = response.json()
    assert body["model"] == "fake-model"
    assert body["frames_analyzed"] == 16
    assert body["summary"] == {"person": 2}  # the dog is below min_confidence (0.4)

    first, second = body["events"]
    assert first["start_seconds"] == pytest.approx(2.0, abs=0.5)
    assert second["start_seconds"] == pytest.approx(6.0, abs=0.5)
    assert first["label"] == "person"


def test_lower_min_confidence_includes_dog(client):
    body = client.post(
        f"{BASE}/detect-objects", params={"sample_fps": 2, "min_confidence": 0.2}
    ).json()

    assert body["summary"] == {"person": 2, "dog": 2}


def test_result_is_saved(client):
    posted = client.post(f"{BASE}/detect-objects").json()
    fetched = client.get(f"{BASE}/objects")

    assert fetched.status_code == 200
    assert fetched.json() == posted


def test_get_before_detection_returns_404(client):
    assert client.get(f"{BASE}/objects").status_code == 404


def test_invalid_parameters_and_unknown_video(client):
    assert client.post(f"{BASE}/detect-objects", params={"sample_fps": 0}).status_code == 422
    assert client.post(f"{BASE}/detect-objects", params={"min_confidence": 2}).status_code == 422
    assert client.post(f"/api/v1/videos/{'4' * 32}/detect-objects").status_code == 404