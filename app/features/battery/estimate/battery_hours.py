def battery_hours(bat, status, power, stop=100):
    """Hours until empty, or until charging stops at `stop` percent. None when unknown."""
    if status not in ("Charging", "Discharging") or not power or abs(power) <= 100_000:
        return None
    average = smoothed_power(status, power)  # the estimate should not jump with every reading
    for kind in ("energy", "charge"):
        now, full = read_int(bat / f"{kind}_now"), read_int(bat / f"{kind}_full")
        volts = read_int(bat / "voltage_now")
        if now is None or not full or (kind == "charge" and volts is None):
            continue
        if kind == "charge":  # micro-amp hours to micro-watt hours
            now, full = now * volts / 1_000_000, full * volts / 1_000_000
        if status == "Discharging":
            return max(0.0, now) / average
        left = full * stop / 100 - now
        # Already past the stop but still charging: the real limit is unknown.
        return left / average if left > 0 else None
    return None


