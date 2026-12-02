def full_speed_get(method):
    """0 or 1, or None when the firmware does not give a clear answer."""
    reply = acpi_call(f"{method} 0x0 0x11 {FULL_SPEED_ID}")
    return int(reply, 16) if reply in ("0x0", "0x1") else None


def full_speed_set(method, value):
    # Argument buffer: feature id then value, both 32-bit little endian
    acpi_call(f"{method} 0x0 0x12 b00000204{int(value):02x}000000")
    return full_speed_get(method) == value


def fan_rpm(method):
    speeds = []
    for feature in FAN_RPM_IDS:
        try:
            value = int(acpi_call(f"{method} 0x0 0x11 {feature}") or "", 16)
        except ValueError:
            continue
        if 0 <= value <= 10000:
            speeds.append(value)
    return speeds


