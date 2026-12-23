import cv2
import numpy as np


def make_video(path, width=320, height=240, fps=10, seconds=2):
    """Create a small real video: a gray frame that gets brighter each frame."""
    writer = cv2.VideoWriter(str(path), cv2.VideoWriter_fourcc(*"mp4v"), fps, (width, height))
    for i in range(fps * seconds):
        frame = np.full((height, width, 3), i * 5 % 256, dtype=np.uint8)
        writer.write(frame)
    writer.release()