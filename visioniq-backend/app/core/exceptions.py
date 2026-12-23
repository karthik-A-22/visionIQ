class VideoValidationError(Exception):
    """Base class for upload problems. Carries the HTTP status to return."""

    status_code = 400

    def __init__(self, message: str) -> None:
        super().__init__(message)
        self.message = message


class UnsupportedVideoType(VideoValidationError):
    status_code = 415


class FileTooLarge(VideoValidationError):
    status_code = 413


class InvalidVideoFile(VideoValidationError):
    status_code = 400

class VideoNotFound(VideoValidationError):
    status_code = 404

class InvalidTimestamp(VideoValidationError):
    status_code = 400

class InvalidFrameRequest(VideoValidationError):
    status_code = 400
