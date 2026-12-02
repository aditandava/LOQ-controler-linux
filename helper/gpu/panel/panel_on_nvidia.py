def panel_on_nvidia():
    drm = SYS / "class/drm"
    for connector in drm.glob("card*-eDP-*"):
        try:
            if read(connector / "status") != "connected":
                continue
            if read(drm / connector.name.split("-")[0] / "device/vendor") == "0x10de":
                return True
        except OSError:
            continue
    return False


def envy(*args):
    return subprocess.run([ENVYCONTROL, *args], capture_output=True, text=True,
                          errors="replace", env=CLEAN_ENV, check=False)


