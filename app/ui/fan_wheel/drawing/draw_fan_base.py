def draw_fan_base(cr, width, height, level, active=True, mirror=False):
    """The parts that do not turn: body and speed line."""
    cr.save()
    fan_space(cr, width, height, mirror)
    draw_housing(cr)
    draw_dial(cr, fan_tint(level, active), level)
    cr.restore()


def draw_fan_rotor(cr, width, height, angle, streak, level, active=True, mirror=False, flow=0.0):
    """The moving parts, every one drawn from scratch. Slow: the Dashboard uses the baked
    layers below instead; this is for pictures made once (tests, previews)."""
    tint = fan_tint(level, active)
    cr.save()
    fan_space(cr, width, height, mirror)
    draw_blur_disc(cr, tint, level)
    draw_blades(cr, angle, tint, level)
    draw_comets(cr, streak * 0.5, tint, level)
    draw_airflow(cr, flow, tint, level)
    draw_hub(cr, angle, tint)
    cr.restore()


# ------------------------------------------------------------ baked layers
# Drawing a fan from scratch costs about 200 paths and a dozen gradients. Doing that 20
# times a second in Python is what made the app hang at high speed. So each layer is
# drawn once into a picture, and a frame only rotates those pictures: a few blits.

