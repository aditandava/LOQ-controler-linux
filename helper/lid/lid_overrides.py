def lid_overrides():
    """Other logind files that also set a lid action: they can win over ours."""
    found = []
    for folder in LOGIND_DIRS:
        for path in sorted(Path(folder).glob("*.conf")):
            if path != LID_DROPIN and "HandleLidSwitch" in (safe_read(path) or ""):
                found.append(str(path))
    return found
