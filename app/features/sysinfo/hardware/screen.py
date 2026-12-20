# ----------------------------------------------------------- system information: screen

PANEL_MAKERS = {"BOE": "BOE", "LGD": "LG Display", "AUO": "AU Optronics", "SDC": "Samsung Display",
                "CMN": "Chimei Innolux", "IVO": "InfoVision", "CSO": "CSOT", "TMX": "Tianma",
                "SHP": "Sharp", "HKC": "HKC", "MEI": "Panasonic", "NCP": "Nanjing CEC Panda"}


def edid_info(data):
    """Maker, model, size and resolution of a screen from its 128 byte EDID block. None if invalid."""
    if len(data) < 128 or data[:8] != bytes([0, 255, 255, 255, 255, 255, 255, 0]):
        return None
    code = (data[8] << 8) | data[9]
    maker = "".join(chr(((code >> shift) & 31) + 64) for shift in (10, 5, 0))
    name, width, height = None, None, None
    for start in (54, 72, 90, 108):
        block = data[start:start + 18]
        if block[:3] == bytes(3) and block[3] == 0xFC:
            name = block[5:].split(b"\n")[0].decode("ascii", "replace").strip()
        elif block[:2] != bytes(2) and width is None:  # the first detailed timing: the native mode
            width = block[2] | ((block[4] & 0xF0) << 4)
            height = block[5] | ((block[7] & 0xF0) << 4)
    inches = math.hypot(data[21], data[22]) / 2.54 if data[21] and data[22] else None
    return {"maker": PANEL_MAKERS.get(maker, maker), "name": name, "inches": inches,
            "width": width, "height": height}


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


