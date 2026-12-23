from pathlib import Path

import cv2

from app.core.exceptions import InvalidVideoFile
from app.schemas.metadata import VideoMetadata


def _decode_fourcc(code: int) -> str:
    """OpenCV stores the codec as a 32-bit int. Unpack it into 4 letters."""
    return "".join(chr((code >> (8 * i)) & 0xFF) for i in range(4)).strip()


def extract_metadata(video_id: str, path: Path) -> VideoMetadata:
    capture = cv2.VideoCapture(str(path))
    try:
        if not capture.isOpened():
            raise InvalidVideoFile("OpenCV could not open this video.")

        width = int(capture.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(capture.get(cv2.CAP_PROP_FRAME_HEIGHT))
        fps = capture.get(cv2.CAP_PROP_FPS)
        frame_count = int(capture.get(cv2.CAP_PROP_FRAME_COUNT))
        codec = _decode_fourcc(int(capture.get(cv2.CAP_PROP_FOURCC)))
    finally:
        capture.release()  # always free the file handle

    if fps <= 0 or frame_count <= 0:
        raise InvalidVideoFile("Video has no readable frames.")

    return VideoMetadata(
        video_id=video_id,
        width=width,
        height=height,
        resolution=f"{width}x{height}",
        fps=round(fps, 2),
        frame_count=frame_count,
        duration_seconds=round(frame_count / fps, 2),
        codec=codec,
        format=path.suffix.lstrip(".").lower(),
        size_bytes=path.stat().st_size,
    )