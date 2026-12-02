def idle_info():
    """Detects current sleep timeout in minutes (5, 10, 30, or 0 for Never)."""
    if not have("hypridle"):
        return None
    if not hypridle_running():
        return {"active": 0, "note": "Idle timer is off (hypridle stopped). Screen will not lock or sleep automatically."}
    conf_path = HYPRIDLE_CONF if HYPRIDLE_CONF.exists() else HYPRIDLE_SHARE
    text = read(conf_path) or ""
    listeners = re.findall(r"listener\s*\{[^}]*\}", text, re.S)
    suspend_sec = None
    max_sec = 0
    for block in listeners:
        m = re.search(r"timeout\s*=\s*(\d+)", block)
        if not m:
            continue
        sec = int(m.group(1))
        max_sec = max(max_sec, sec)
        if classify_listener(block) == "suspend":
            suspend_sec = sec
    target_sec = suspend_sec if suspend_sec is not None else max_sec
    mins = round(target_sec / 60) if target_sec else 0
    active = mins if mins in (5, 10, 30) else None
    detail = f"Sleep after {mins} min of inactivity." if mins else "Custom hypridle timer active."
    return {"active": active, "note": f"{detail} Stages: dim → lock (hyprlock) → screen off → sleep."}


