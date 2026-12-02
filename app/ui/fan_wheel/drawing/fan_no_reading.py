# --------------------------------------------------------------------- one fan

FAN_NO_READING = (0.55, 0.57, 0.64, 1.0)  # grey: the speed is unknown


def fan_tint(level, active=True):
    return (speed_color(level) if active else FAN_NO_READING)[:3]


def fan_light(tint, amount):
    """The speed colour mixed with white, for reflections and threads of air."""
    return tuple(part + (1.0 - part) * amount for part in tint)


def fan_space(cr, width, height, mirror):
    """Moves and scales `cr` so that the 400 x 400 fan fills the middle of the area."""
    scale = min(width, height) / 400
    cr.translate((width - 400 * scale) / 2, (height - 400 * scale) / 2)
    cr.scale(scale, scale)
    if mirror:
        cr.translate(400, 0)
        cr.scale(-1, 1)


