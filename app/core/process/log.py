def log(message):
    """Append a line to ~/.cache/loq-center/log (kept small). Never raises."""
    try:
        LOG_FILE.parent.mkdir(parents=True, exist_ok=True)
        if LOG_FILE.exists() and LOG_FILE.stat().st_size > 200_000:
            LOG_FILE.replace(LOG_FILE.with_suffix(".old"))
        with LOG_FILE.open("a", encoding="utf-8") as handle:
            handle.write(f"{time.strftime('%Y-%m-%d %H:%M:%S')} {message}\n")
    except OSError:
        pass


FAILURES = {}  # name -> how many times in a row guarded() has seen it fail


