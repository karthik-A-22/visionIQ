def format_timestamp(seconds: float) -> str:
    """125.9 -> '2:05', 3725 -> '1:02:05'"""
    hours, rest = divmod(int(seconds), 3600)
    minutes, secs = divmod(rest, 60)
    if hours:
        return f"{hours}:{minutes:02d}:{secs:02d}"
    return f"{minutes}:{secs:02d}"