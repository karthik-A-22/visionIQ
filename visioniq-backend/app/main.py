from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.api.router import api_router
from app.core.config import get_settings
from app.core.exceptions import VideoValidationError

settings = get_settings()

app = FastAPI(title=settings.app_name, version=settings.app_version)

# Allows the React app (added later) to call this API from the browser.
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api_router)


@app.exception_handler(VideoValidationError)
async def video_validation_handler(request: Request, exc: VideoValidationError) -> JSONResponse:
    """Turn our own exceptions into clean JSON error responses."""
    return JSONResponse(status_code=exc.status_code, content={"detail": exc.message})
