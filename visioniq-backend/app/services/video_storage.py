import re
import uuid
from dataclasses import dataclass
from pathlib import Path

from fastapi import UploadFile

from app.core.config import Settings
from app.core.exceptions import (
    FileTooLarge,
    InvalidVideoFile,
    UnsupportedVideoType,
    VideoNotFound,
)

CHUNK_SIZE = 1024 * 1024  # read the upload 1 MB at a time


@dataclass
class StoredVideo:
    video_id: str
    original_filename: str
    stored_path: Path
    size_bytes: int


def _has_valid_signature(extension: str, header: bytes) -> bool:
    """Check the first bytes of the file ("magic bytes") match its extension.

    The extension and content-type come from the client, so they can lie.
    The file's own first bytes are much harder to fake by accident.
    """
    if extension in {".mp4", ".mov"}:
        return header[4:8] == b"ftyp"
    if extension in {".mkv", ".webm"}:
        return header[:4] == b"\x1a\x45\xdf\xa3"
    if extension == ".avi":
        return header[:4] == b"RIFF" and header[8:12] == b"AVI "
    return False


async def save_upload(file: UploadFile, settings: Settings) -> StoredVideo:
    original_name = file.filename or ""
    extension = Path(original_name).suffix.lower()

    # 1. Validate the extension
    if extension not in settings.allowed_extensions:
        allowed = ", ".join(sorted(settings.allowed_extensions))
        raise UnsupportedVideoType(f"Unsupported file type '{extension}'. Allowed: {allowed}")

    # 2. Validate the content (first chunk)
    first_chunk = await file.read(CHUNK_SIZE)
    if not first_chunk:
        raise InvalidVideoFile("The uploaded file is empty.")
    if not _has_valid_signature(extension, first_chunk[:12]):
        raise InvalidVideoFile("File content does not look like a valid video.")

    # 3. Stream to disk under a generated name (never trust the client's filename)
    video_id = uuid.uuid4().hex
    settings.upload_dir.mkdir(parents=True, exist_ok=True)
    stored_path = settings.upload_dir / f"{video_id}{extension}"

    size = 0
    chunk = first_chunk
    try:
        with open(stored_path, "wb") as out:
            while chunk:
                size += len(chunk)
                if size > settings.max_upload_bytes:
                    raise FileTooLarge(f"File exceeds the {settings.max_upload_mb} MB limit.")
                out.write(chunk)
                chunk = await file.read(CHUNK_SIZE)
    except Exception:
        stored_path.unlink(missing_ok=True)  # don't leave half-written files behind
        raise

    return StoredVideo(video_id, original_name, stored_path, size)

def find_video_path(video_id: str, settings: Settings) -> Path:
    """Find a stored video by its id."""
    # video_id comes from the URL, so make sure it is only hex characters.
    # This blocks tricks like "../../etc/passwd".
    if not re.fullmatch(r"[0-9a-f]{32}", video_id):
        raise VideoNotFound("Invalid video id.")

    matches = list(settings.upload_dir.glob(f"{video_id}.*"))
    if not matches:
        raise VideoNotFound(f"No video found with id {video_id}.")
    return matches[0]