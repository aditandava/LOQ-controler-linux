# --------------------------------------------------------------- fan speed look

FAN_RPM_FULL = 6000.0  # fan speed drawn at top speed and fully blue
FAN_BLADES = 15
FAN_FPS = 20  # pictures a second while a fan turns: low on purpose, the blur shows the speed


def fan_level(rpm):
    """0 for a stopped or unknown fan, rising to 1 at FAN_RPM_FULL."""
    if not rpm or rpm <= 0:
        return 0.0
    return min(1.0, rpm / FAN_RPM_FULL)


def spin_rate_for(level):
    """Turns per second of the blades for a level between 0 and 1. A stopped fan does not turn.

    The real speed is far too fast to draw, and a fan drawn too fast looks like it turns
    backwards or stands still (the wagon wheel effect). At most 0.55 turns per second: at
    FAN_FPS (20) pictures a second that is under half the angle between two of the 15
    blades, so the blades always seem to turn forwards. The ghost blades baked into the
    picture, a soft disc and streams of air (rotor/) show the rest of the speed."""
    return 0.0 if level <= 0 else 0.10 + 0.45 * level


def streak_rate_for(level):
    """Turns per second of the the reflection that circles the rim."""
    return 0.0 if level <= 0 else 0.25 + 1.2 * level


