import math


def evenly_spaced_timestamps(duration: float, count: int) -> list[float]:
    """Split the video into `count` equal parts and take the middle of each.

    duration=10, count=5 -> [1.0, 3.0, 5.0, 7.0, 9.0]
    Using the middle avoids the (often black) first and last frames.
    """
    segment = duration / count
    return [(i + 0.5) * segment for i in range(count)]


def interval_timestamps(duration: float, interval: float) -> list[float]:
    """One timestamp every `interval` seconds, starting at 0.

    duration=3.5, interval=1 -> [0, 1, 2, 3]
    """
    count = math.ceil(duration / interval)
    return [i * interval for i in range(count)]