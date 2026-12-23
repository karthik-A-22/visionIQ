import pytest
from fastapi.testclient import TestClient

from app.core.config import Settings, get_settings
from app.main import app
from app.services.detector import Detection, get_detector
from tests.helpers import make_scene_video

DARK, BRIGHT = (0, 0, 0), (255, 255, 255)
VIDEO_ID = "3" * 32
BASE = f"/api/v1/videos/{VIDEO_ID}"


class FakeDetector:
    name = "fake-model"

    def detect(self, frame):
        if frame.mean() > 128:
            return [Detection("person", 0.9, (0, 0, 1, 1)), Detection("dog", 0.5, (0, 0, 1, 1))]
        return []


@pytest.fixture
def client(tmp_path):
    uploads = tmp_path / "uploads"
    uploads.mkdir()
    make_scene_video(uploads / f"{VIDEO_ID}.mp4", [DARK, BRIGHT, DARK, BRIGHT])
    settings = Settings(
        upload_dir=uploads,
        detections_dir=tmp_path / "detections",
        analysis_dir=tmp_path / "analysis",
        thumbnail_dir=tmp_path / "thumbs",
        frames_dir=tmp_path / "frames",
    )
    app.dependency_overrides[get_settings] = lambda: settings
    app.dependency_overrides[get_detector] = lambda: FakeDetector()
    yield TestClient(app)
    app.dependency_overrides.clear()


def detect(client):
    client.post(f"{BASE}/detect-objects", params={"sample_fps": 2})


def test_search_finds_both_appearances(client):
    detect(client)
    body = client.get(f"{BASE}/search", params={"q": "When does a person enter the room?"}).json()

    assert body["labels"] == ["person"]
    assert body["total_matches"] == 2
    assert body["results"][0]["timestamp_seconds"] == pytest.approx(2.0, abs=0.5)
    assert body["results"][1]["timestamp_seconds"] == pytest.approx(6.0, abs=0.5)
    assert body["message"] is None


def test_scene_numbers_added_when_video_was_analyzed(client):
    detect(client)
    client.post(f"{BASE}/analyze")
    results = client.get(f"{BASE}/search", params={"q": "person"}).json()["results"]

    assert [r["scene_index"] for r in results] == [1, 3]


def test_no_scene_numbers_without_analysis(client):
    detect(client)
    results = client.get(f"{BASE}/search", params={"q": "person"}).json()["results"]

    assert results[0]["scene_index"] is None


def test_leaving_uses_end_time(client):
    detect(client)
    body = client.get(f"{BASE}/search", params={"q": "when does the person leave"}).json()

    assert body["moment"] == "end"
    assert body["results"][0]["timestamp_seconds"] == body["results"][0]["end_seconds"]


def test_ignored_words_are_explained(client):
    detect(client)
    body = client.get(f"{BASE}/search", params={"q": "a red dog"}).json()

    assert body["ignored_terms"] == ["red"]
    assert body["total_matches"] == 2
    assert "Ignored" in body["message"]


def test_unknown_object_gives_helpful_message(client):
    detect(client)
    body = client.get(f"{BASE}/search", params={"q": "find a unicorn"}).json()

    assert body["results"] == []
    assert "couldn't find" in body["message"]


def test_object_not_in_video(client):
    detect(client)
    body = client.get(f"{BASE}/search", params={"q": "any cat?"}).json()

    assert body["total_matches"] == 0
    assert "No cat found" in body["message"]


def test_limit(client):
    detect(client)
    body = client.get(f"{BASE}/search", params={"q": "person", "limit": 1}).json()

    assert body["total_matches"] == 2
    assert len(body["results"]) == 1


def test_requires_detection_first(client):
    assert client.get(f"{BASE}/search", params={"q": "person"}).status_code == 404


def test_validation(client):
    assert client.get(f"{BASE}/search").status_code == 422
    assert client.get(f"{BASE}/search", params={"q": ""}).status_code == 422
    assert client.get(f"{BASE}/search", params={"q": "x", "limit": 0}).status_code == 422