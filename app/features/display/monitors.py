# ---------------------------------------------------------------------- display

def monitors():
    code, out, _ = run(["hyprctl", "-j", "monitors"], timeout=5)
    if code != 0:
        return []
    try:
        data = json.loads(out)
    except ValueError:
        return []
    return data if isinstance(data, list) else []


def internal_monitor():
    return next((m for m in monitors() if str(m.get("name", "")).startswith("eDP")), None)


def refresh_options(monitor):
    """Maps a rounded refresh rate to a Hyprland mode string at the current resolution."""
    found = {}
    for mode in monitor.get("availableModes", []):
        match = re.fullmatch(r"(\d+)x(\d+)@(\d+(?:\.\d+)?)Hz", str(mode))
        if not match:
            continue
        width, height, rate = int(match[1]), int(match[2]), float(match[3])
        if width == monitor.get("width") and height == monitor.get("height"):
            found.setdefault(round(rate), f"{width}x{height}@{match[3]}")
    return dict(sorted(found.items()))


