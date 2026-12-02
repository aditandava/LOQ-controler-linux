# ------------------------------------------------------------------- brightness

def led_info(path):
    value, top = read_int(path / "brightness"), read_int(path / "max_brightness")
    if value is None or not top:
        return None
    return {"name": path.name, "value": value, "max": top}


def backlight_info():
    if not have("brightnessctl"):
        return None
    devices = sorted((SYS / "class/backlight").glob("*"),
                     key=lambda p: (not p.name.startswith(("intel", "amdgpu")), p.name))
    for dev in devices:
        info = led_info(dev)
        if info:
            return info
    return None


