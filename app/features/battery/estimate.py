# ------------------------------------------------------- time left on the battery

POWER_WINDOW = 45.0  # seconds of power readings averaged for the time-left estimate
power_samples = []  # (time, status, micro-watts), newest last
BATTERY_CARE_PERCENT = 80  # where Battery care usually stops; the firmware does not say


def smoothed_power(status, power, now=None):
    """The average of the power readings of the last POWER_WINDOW seconds in this charging state."""
    now = time.monotonic() if now is None else now
    power_samples[:] = [s for s in power_samples if now - s[0] <= POWER_WINDOW and s[1] == status]
    power_samples.append((now, status, abs(power)))
    return sum(s[2] for s in power_samples) / len(power_samples)


def charge_stop(bat):
    """(percentage where charging stops, True when that is only the usual figure)."""
    end = read_int(bat / "charge_control_end_threshold")
    if end is not None and 0 < end < 100:
        return end, False
    charge = charge_info()
    if charge and charge["active"] == "Long_Life":
        return BATTERY_CARE_PERCENT, True
    return 100, False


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


