# ------------------------------------------------------------------------ meters: maths

def meter_clamp(value, low=0.0, high=1.0):
    return max(low, min(high, value))


def meter_mix(a, b, amount):
    return tuple(x + (y - x) * amount for x, y in zip(a, b))


def meter_ramp(stops, level):
    """The colour at `level` along (position, colour) stops."""
    level = meter_clamp(level)
    for (p0, c0), (p1, c1) in zip(stops, stops[1:]):
        if level <= p1:
            return meter_mix(c0, c1, (level - p0) / (p1 - p0))
    return stops[-1][1]


def meter_phase(clock, seconds, delay=0.0):
    """Where a loop of `seconds` is at `clock`, from 0 up to 1, starting after `delay`."""
    return ((clock - delay) / seconds) % 1.0


def meter_rise(phase):
    """Fades in over the first part of a loop and out over the last: for things that drift up."""
    return meter_clamp(min(phase / 0.15, (1.0 - phase) / 0.3))


def meter_bump(phase):
    """A smooth 0 - 1 - 0 swell over one loop."""
    return 0.5 - 0.5 * math.cos(2 * math.pi * phase)


def meter_ease(level, target, dt):
    """Moves `level` towards `target`: quick at first, then gently."""
    level += (target - level) * min(1.0, dt * 2.5)
    return target if abs(level - target) < 0.002 else level


def battery_tint(level):
    """Green while the battery is well charged, amber and then red as it runs low."""
    if level < 0.2:
        return METER_BATTERY_RED
    if level < 0.4:
        return meter_mix(METER_BATTERY_RED, METER_BATTERY_AMBER, (level - 0.2) / 0.2)
    return meter_mix(METER_BATTERY_AMBER, METER_BATTERY_GREEN, meter_clamp((level - 0.4) / 0.2))


