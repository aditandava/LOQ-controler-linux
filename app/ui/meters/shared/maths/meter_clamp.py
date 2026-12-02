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


