def load_watch_seconds():
    """How often (in seconds) the wallpaper watcher looks at the desktop: one of WATCH_OPTS, default 2."""
    try:
        value = json.loads(RGB_JSON.read_text()).get("watch_seconds")
        return value if value in [seconds for seconds, _label in WATCH_OPTS] else WATCH_DEFAULT
    except (OSError, ValueError, TypeError, AttributeError):
        return WATCH_DEFAULT


def hyde_installed():
    """True when HyDE is on this system. It reports every change at once, so the check time is not offered."""
    return (CONFIG_DIR / "hyde").is_dir()
