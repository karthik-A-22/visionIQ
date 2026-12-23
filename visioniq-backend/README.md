# VisionIQ - AI Video Intelligence Platform (Backend)

FastAPI backend that analyzes videos: metadata, thumbnails, frames, scene changes and object detection.

## Setup

Requires Python 3.10+.

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements-dev.txt
cp .env.example .env             # Windows: copy .env.example .env
uvicorn app.main:app --reload
```

- API docs (try every endpoint here): http://localhost:8000/docs
- Health check: http://localhost:8000/api/v1/health

Object detection uses YOLO (`ultralytics`, which installs PyTorch). The model weights download
automatically the first time you call `detect-objects`. Everything else works without it.

## API

All routes are under `/api/v1`.

| Method | Path | What it does |
|---|---|---|
| GET | `/health` | Service status |
| POST | `/videos/upload` | Upload a video (validated by extension, content and size) |
| GET | `/videos/{id}/metadata` | Duration, resolution, FPS, codec, format |
| POST | `/videos/{id}/thumbnail?timestamp=` | Create a thumbnail |
| GET | `/videos/{id}/thumbnail` | Download the thumbnail (JPEG) |
| POST | `/videos/{id}/frames?count=` or `?interval=` | Extract evenly spaced frames |
| GET | `/videos/{id}/frames/{frame_index}` | Download one extracted frame |
| GET | `/videos/{id}/scenes?threshold=&min_scene_seconds=&sample_fps=` | Detect scene changes |
| POST | `/videos/{id}/analyze?frame_count=` | Metadata + thumbnail + frames + scenes, saved as JSON |
| GET | `/videos/{id}/analysis` | Read the saved analysis |
| POST | `/videos/{id}/detect-objects?sample_fps=&min_confidence=` | YOLO detection, merged into events |
| GET | `/videos/{id}/objects` | Read the saved detection result |
| GET | `/videos/{id}/search?q=&limit=` | Search detected objects with a plain-English question |

Typical flow: upload, then analyze, then detect-objects.

## Configuration

Settings come from environment variables or a `.env` file (see `.env.example`). Main ones:
`MAX_UPLOAD_MB`, `UPLOAD_DIR`, `THUMBNAIL_WIDTH`, `FRAME_WIDTH`, `MAX_FRAMES_PER_REQUEST`, `YOLO_MODEL`.

## Project structure

```
app/
  main.py              app setup, CORS, error handler
  core/
    config.py          settings
    exceptions.py      custom errors with HTTP status codes
  api/
    router.py          combines all routers under /api/v1
    routes/            HTTP only: read the request, call a service, return a schema
  schemas/             Pydantic models for responses
  services/            the real work
    video_storage.py   save and find uploads
    video_reader.py    open a video safely and sample frames
    video_metadata.py, thumbnail.py, frame_extractor.py
    sampling.py        pure: which timestamps to pick
    scene_detection.py (OpenCV) + scene_logic.py (pure decisions)
    detector.py        YOLO wrapper behind a small interface
    object_detection.py (runs the detector) + event_logic.py (interval merging)
    analysis.py        combines the steps and saves the result
tests/                 pytest: unit tests plus API tests on generated videos
storage/               uploads and results (git-ignored)
```

Design rules: routes stay thin, services do the work, and decision logic is kept in pure functions
so it can be tested without video files.

## Development

```bash
pytest          # run all tests
ruff check .    # lint
```

Tests create tiny videos with OpenCV and use a fake detector, so they need no model download.

## Roadmap

- [x] Phase 2: FastAPI backend, validation, file upload, error handling
- [x] Phase 3: metadata, thumbnails, frame extraction, scene detection, analysis endpoint
- [x] Phase 4: YOLO object detection with timestamped events
- [ ] Phase 5: video summary, natural-language search (CLIP / embeddings)
- [ ] Phase 6: speech transcription (Whisper) and audio search
- [ ] Phase 7: React dashboard
- [ ] Phase 8: database (PostgreSQL + pgvector), background jobs (Celery + Redis), auth, Docker, AWS