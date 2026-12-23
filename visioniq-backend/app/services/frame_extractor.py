import math
import shutil
from pathlib import Path

import cv2

from app.core.config import Settings
from app.core.exceptions import InvalidFrameRequest, InvalidVideoFile, VideoNotFound
from app.schemas.frames import FrameInfo, FramesResponse
from app.services.image_utils import resize_to_width
from app.services.sampling import evenly_spaced_timestamps, interval_timestamps


def get_frame_path(video_id: str, frame_index: int, settings: Settings) -> Path:
    return settings.frames_dir / video_id / f"frame_{frame_index:06d}.jpg"


def require_frame(video_id: str, frame_index: int, settings: Settings) -> Path:
    path = get_frame_path(video_id, frame_index, settings)
    if not path.exists():
        raise VideoNotFound(f"Frame {frame_index} has not been extracted.")
    return path


def extract_frames(
    video_id: str,
    video_path: Path,
    settings: Settings,
    count: int | None = None,
    interval: float | None = None,
) -> FramesResponse:
    if count is not None and interval is not None:
        raise InvalidFrameRequest("Use either 'count' or 'interval', not both.")
    if count is None and interval is None:
        count = 5

    capture = cv2.VideoCapture(str(video_path))
    try:
        if not capture.isOpened():
            raise InvalidVideoFile("OpenCV could not open this video.")

        fps = capture.get(cv2.CAP_PROP_FPS)
        frame_count = int(capture.get(cv2.CAP_PROP_FRAME_COUNT))
        if fps <= 0 or frame_count <= 0:
            raise InvalidVideoFile("Video has no readable frames.")
        duration = frame_count / fps

        # 1. Decide WHICH timestamps we want (check the size before building the list)
        requested = count if count is not None else math.ceil(duration / interval)
        if requested > settings.max_frames_per_request:
            raise InvalidFrameRequest(
                f"This would extract {requested} frames. The limit is "
                f"{settings.max_frames_per_request}."
            )
        if count is not None:
            timestamps = evenly_spaced_timestamps(duration, count)
        else:
            timestamps = interval_timestamps(duration, interval)

        # 2. Convert to frame numbers. A dict removes duplicates automatically.
        wanted: dict[int, float] = {}
        for t in timestamps:
            index = min(int(t * fps), frame_count - 1)
            wanted.setdefault(index, round(index / fps, 2))

        # 3. Replace any frames extracted earlier for this video
        out_dir = settings.frames_dir / video_id
        shutil.rmtree(out_dir, ignore_errors=True)
        out_dir.mkdir(parents=True)

        # 4. Read the video once, front to back
        frames: list[FrameInfo] = []
        for index in range(max(wanted) + 1):
            if not capture.grab():  # move to the next frame (cheap)
                break
            if index not in wanted:
                continue
            success, frame = capture.retrieve()  # turn it into an array (costly)
            if not success:
                continue
            frame = resize_to_width(frame, settings.frame_width)
            cv2.imwrite(
                str(get_frame_path(video_id, index, settings)),
                frame,
                [cv2.IMWRITE_JPEG_QUALITY, 85],
            )
            frames.append(
                FrameInfo(
                    frame_index=index,
                    timestamp_seconds=wanted[index],
                    url=f"/api/v1/videos/{video_id}/frames/{index}",
                )
            )
    finally:
        capture.release()

    if not frames:
        raise InvalidVideoFile("Could not read any frames from this video.")
    return FramesResponse(video_id=video_id, count=len(frames), frames=frames)