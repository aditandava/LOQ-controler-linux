def display_rows():
    """The screens that are connected: built-in panel first."""
    rows = []
    for connector in sorted((SYS / "class/drm").glob("card*-*")):
        if read(connector / "status") != "connected":
            continue
        try:
            info = edid_info((connector / "edid").read_bytes())
        except OSError:
            info = None
        kind = connector.name.split("-", 1)[1]
        text = "Connected"
        if info:
            parts = [" ".join(p for p in (info["maker"], info["name"]) if p),
                     f'{info["inches"]:.1f}"' if info["inches"] else None,
                     f'{info["width"]}×{info["height"]}' if info["width"] else None]
            text = " · ".join(p for p in parts if p)
        rows.append((("Built-in screen" if kind.startswith("eDP") else kind), text))
    return rows


