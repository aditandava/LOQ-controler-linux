# --------------------------------------------------------- system information: keyboard

def keyboard_rows(text=None):
    """Keyboards the kernel knows. Firmware does not tell the keyboard's own model number."""
    text = (PROC / "bus/input/devices").read_text(errors="replace") if text is None else text
    rows = []
    for block in text.split("\n\n"):
        name = next((l.split('"')[1] for l in block.splitlines() if l.startswith("N:") and '"' in l), None)
        ids = next((l for l in block.splitlines() if l.startswith("I:")), "")
        handlers = next((l for l in block.splitlines() if l.startswith("H:")), "")
        events = next((l.split("=")[1].strip() for l in block.splitlines() if l.startswith("B: EV=")), "0")
        if not name or "kbd" not in handlers or not int(events, 16) & (1 << 20):  # real keys repeat
            continue
        if any(word in name for word in ("Consumer", "System Control", "Control", "Button", "Video")):
            continue
        fields = dict(part.split("=") for part in ids[3:].split() if "=" in part)
        built_in = fields.get("Bus") == "0011"
        rows.append(("Built-in keyboard" if built_in else "Keyboard",
                     f"{name} (id {fields.get('Vendor', '?')}:{fields.get('Product', '?')})"))
    if rows:
        rows.append(("Keyboard model number", "Not provided by the firmware: look under the laptop or in the manual"))
    return rows


