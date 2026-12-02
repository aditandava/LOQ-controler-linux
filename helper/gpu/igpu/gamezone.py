def gamezone(method, number, value=0):
    """One GameZone call. The number the firmware answers, or None on an error."""
    reply = acpi_call(f"{method} 0x0 0x{number:02x} b{value:02x}000000")
    if reply is None or not re.fullmatch(r"0x[0-9a-fA-F]+", reply):
        return None
    return int(reply, 16)


def igpu_method():
    """The firmware method path when the laptop has an "iGPU only" mode, else None."""
    method = wmi_method(GAMEZONE_GUID)
    if method is None or not gamezone(method, IGPU_SUPPORT):
        return None
    return method


def igpu_state(method):
    """"hybrid", "integrated", "auto" or None."""
    value = gamezone(method, IGPU_GET)
    return next((name for name, number in IGPU_MODES.items() if number == value), None)


def igpu_report():
    """Read-only: used by the app to show the real firmware mode."""
    method = igpu_method()
    print((igpu_state(method) if method else None) or "unsupported")


