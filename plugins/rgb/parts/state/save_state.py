def save_state(profiles, active=0, hyde_mode=None, hyde_brightness=None, watch_seconds=None):
    if hyde_mode is None:
        hyde_mode = load_hyde_mode()
    if hyde_brightness is None:
        hyde_brightness = load_hyde_brightness()
    if watch_seconds is None:
        watch_seconds = load_watch_seconds()
    RGB_JSON.parent.mkdir(parents=True, exist_ok=True)
    part = RGB_JSON.with_suffix(".tmp")  # write beside the file, then swap: never half a file
    part.write_text(json.dumps(
        {"active": active, "hyde_mode": hyde_mode, "hyde_brightness": hyde_brightness,
         "watch_seconds": watch_seconds, "profiles": profiles}, indent=2))
    part.replace(RGB_JSON)


