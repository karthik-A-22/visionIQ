import cv2
import numpy as np


def resize_to_width(frame: np.ndarray, target_width: int) -> np.ndarray:
    """Shrink a frame to target_width, keeping the aspect ratio. Never enlarges."""
    height, width = frame.shape[:2]
    if width <= target_width:
        return frame
    scale = target_width / width
    return cv2.resize(frame, (target_width, int(height * scale)), interpolation=cv2.INTER_AREA)