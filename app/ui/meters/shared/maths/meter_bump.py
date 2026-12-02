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


