import cv2
import numpy as np


def make_video(path, width=320, height=240, fps=10, seconds=2):
    """Create a small real video: a gray frame that gets brighter each frame."""
    writer = cv2.VideoWriter(str(path), cv2.VideoWriter_fourcc(*"mp4v"), fps, (width, height))
    for i in range(fps * seconds):
        frame = np.full((height, width, 3), i * 5 % 256, dtype=np.uint8)
        writer.write(frame)
    writer.release()

def make_scene_video(path, colors, fps=10, seconds_per_scene=2, width=320, height=240):
    """Create a video made of solid-colour scenes, e.g. colors=[RED, BLUE] -> 2 scenes."""
    writer = cv2.VideoWriter(str(path), cv2.VideoWriter_fourcc(*"mp4v"), fps, (width, height))
    for color in colors:  # color is (blue, green, red)
        frame = np.full((height, width, 3), color, dtype=np.uint8)
        for _ in range(fps * seconds_per_scene):
            writer.write(frame)
    writer.release()