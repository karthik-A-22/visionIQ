# VisionIQ - AI Video Intelligence Platform (Backend)

FastAPI backend for analyzing and searching video content.

## Setup

Requires Python 3.10+.

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements-dev.txt
cp .env.example .env             # Windows: copy .env.example .env
uvicorn app.main:app --reload
```

- Health check: http://localhost:8000/api/v1/health
- API docs: http://localhost:8000/docs

## Tests

```bash
pytest
```

## Structure

```
app/
  main.py       app entry point
  core/         settings
  api/routes/   HTTP endpoints
  schemas/      request and response models
  services/     business logic (video processing goes here)
tests/          automated tests
```

## Roadmap

- [x] Project setup and health check
- [ ] Video upload and validation
- [ ] Video metadata (duration, resolution, FPS, format)
- [ ] Thumbnail and frame extraction
- [ ] Scene detection and object detection
- [ ] Transcription and AI search
