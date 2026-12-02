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


