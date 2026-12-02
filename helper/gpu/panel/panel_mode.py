def panel_mode():
    """Which GPU drives the built-in screen right now: "hybrid" (Intel or AMD graphics),
    "dgpu" (NVIDIA) or None when it cannot be told."""
    drm = SYS / "class/drm"
    vendors = set()
    for connector in drm.glob("card*-eDP-*"):
        if safe_read(connector / "status") == "connected":
            vendors.add(safe_read(drm / connector.name.split("-")[0] / "device/vendor"))
    if vendors == {"0x10de"}:
        return "dgpu"
    if vendors and vendors <= {"0x8086", "0x1002"}:  # Intel or AMD
        return "hybrid"
    return None


