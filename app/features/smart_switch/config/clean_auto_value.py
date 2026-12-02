def clean_auto_value(key, value):
    """A saved value that makes sense, or None, which means 'leave this setting alone'."""
    if key == "profile":
        return value if isinstance(value, str) and re.fullmatch(r"[a-z-]{2,30}", value) else None
    if key == "refresh":
        return value if _is_int(value) and 24 <= value <= 500 else None
    if key == "idle":
        return value if _is_int(value) and value in IDLE_PRESETS else None
    if key == "brightness":
        return value if _is_int(value) and 5 <= value <= 100 else None
    return None


