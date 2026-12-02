def mux_read(method, method_id):
    reply = acpi_call(f"{method} 0x0 0x{method_id:02x} b00000000")
    return int(reply, 16) if reply in ("0x0", "0x1") else None


def mux_supported(method):
    """True when the firmware says it has a switchable MUX. Most models answer 1,
    the LOQ 15IRX9 (83DV) answers 2, and 0 or an error means no."""
    reply = acpi_call(f"{method} 0x0 0x{MUX_SUPPORTED:02x} b00000000")
    return reply in ("0x1", "0x2")


def mux_firmware():
    """(method path, "hybrid" or "dgpu") when the firmware reports a switchable MUX."""
    method = wmi_method(GAMEZONE_GUID)
    if method is None or not mux_supported(method):
        return None, None
    value = mux_read(method, MUX_GET)
    return method, next((name for name, number in MUX_MODES.items() if number == value), None)


def mux_unreachable():
    """True on a Lenovo with the firmware method, when it cannot be asked (no acpi_call)."""
    method = wmi_method(GAMEZONE_GUID)
    return method is not None and acpi_call(f"{method} 0x0 0x{MUX_SUPPORTED:02x} b00000000") is None


