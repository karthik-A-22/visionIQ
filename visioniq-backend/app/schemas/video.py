from pydantic import BaseModel


class VideoUploadResponse(BaseModel):
    video_id: str
    filename: str
    size_bytes: int
    message: str = "Video uploaded successfully"
