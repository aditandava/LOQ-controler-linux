# --------------------------------------------------------------------- graphics

def nvidia_state():
    """Reads sysfs only, so it never wakes a sleeping GPU."""
    for dev in (SYS / "bus/pci/devices").glob("*"):
        if read(dev / "vendor") == "0x10de" and (read(dev / "class") or "").startswith("0x03"):
            return read(dev / "power/runtime_status") or "unknown"
    return "off"


def panel_on_nvidia():
    drm = SYS / "class/drm"
    for connector in drm.glob("card*-eDP-*"):
        if read(connector / "status") == "connected":
            if read(drm / connector.name.split("-")[0] / "device/vendor") == "0x10de":
                return True
    return False


def gpu_mode():
    if not os.path.exists(ENVYCONTROL):
        return None
    code, out, _ = run([ENVYCONTROL, "--query"])
    return out if code == 0 and out in ("integrated", "hybrid", "nvidia") else "unknown"


