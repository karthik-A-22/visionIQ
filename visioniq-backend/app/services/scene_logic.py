from app.schemas.scenes import Scene


def find_cuts(
    distances: list[tuple[float, float]],
    threshold: float,
    min_scene_seconds: float,
) -> list[float]:
    """Decide where scene cuts happen.

    distances: (timestamp, how different this frame is from the previous one)
    A cut needs a big difference AND the scene before it must be long enough,
    so a camera flash or flicker doesn't create a tiny fake scene.
    """
    cuts: list[float] = []
    last_cut = 0.0
    for timestamp, distance in distances:
        if distance > threshold and timestamp - last_cut >= min_scene_seconds:
            cuts.append(timestamp)
            last_cut = timestamp
    return cuts


def build_scenes(cuts: list[float], duration: float) -> list[Scene]:
    """Turn cut times into scenes: cuts [2, 4] in a 6s video -> (0-2), (2-4), (4-6)."""
    boundaries = [0.0, *cuts, duration]
    return [
        Scene(
            scene_index=i,
            start_seconds=round(start, 2),
            end_seconds=round(end, 2),
            duration_seconds=round(end - start, 2),
        )
        for i, (start, end) in enumerate(zip(boundaries, boundaries[1:], strict=False))
    ]