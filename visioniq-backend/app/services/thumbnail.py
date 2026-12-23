from pathlib import Path

import cv2

from app.core.config import Settings
from app.core.exceptions import InvalidTimestamp, InvalidVideoFile, VideoNotFound
from app.schemas.thumbnail import ThumbnailResponse
from app.services.image_utils import resize_to_width


def get_thumbnail_path(video_id: str, settings: Settings) -> Path:
    return settings.thumbnail_dir / f"{video_id}.jpg"


def generate_thumbnail(
    video_id: str,
    video_path: Path,
    settings: Settings,
    timestamp: float | None = None,
) -> ThumbnailResponse:
    capture = cv2.VideoCapture(str(video_path))
    try:
        if not capture.isOpened():
            raise InvalidVideoFile("OpenCV could not open this video.")

        fps = capture.get(cv2.CAP_PROP_FPS)
        frame_count = int(capture.get(cv2.CAP_PROP_FRAME_COUNT))
        if fps <= 0 or frame_count <= 0:
            raise InvalidVideoFile("Video has no readable frames.")
        duration = frame_count / fps

        # The very first frame is often black, so default to 10% into the video.
        if timestamp is None:
            timestamp = duration * 0.1
        if not 0 <= timestamp <= duration:
            raise InvalidTimestamp(f"Timestamp must be between 0 and {duration:.2f} seconds.")

        # Convert seconds -> frame number, and stay inside the video.
        frame_index = min(int(timestamp * fps), frame_count - 1)

        # Jump to that frame, then read it.
        capture.set(cv2.CAP_PROP_POS_FRAMES, frame_index)
        success, frame = capture.read()
    finally:
        capture.release()

    if not success:
        raise InvalidVideoFile("Could not read a frame at that position.")

    # frame is a numpy array with shape (height, width, 3)
    frame = resize_to_width(frame, settings.thumbnail_width)
    height, width = frame.shape[:2]

    settings.thumbnail_dir.mkdir(parents=True, exist_ok=True)
    saved = cv2.imwrite(
        str(get_thumbnail_path(video_id, settings)),
        frame,
        [cv2.IMWRITE_JPEG_QUALITY, 85],
    )
    if not saved:
        raise InvalidVideoFile("Could not save the thumbnail.")

    return ThumbnailResponse(
        video_id=video_id,
        timestamp_seconds=round(frame_index / fps, 2),
        frame_index=frame_index,
        width=width,
        height=height,
        url=f"/api/v1/videos/{video_id}/thumbnail",
    )


def require_thumbnail(video_id: str, settings: Settings) -> Path:
    path = get_thumbnail_path(video_id, settings)
    if not path.exists():
        raise VideoNotFound("Thumbnail not generated yet. Call POST on this URL first.")
    return path