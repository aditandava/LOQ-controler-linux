def bake_rotor_steps(width, height, scale, level, active, mirror):
    """The layers that turn, and the top layer that does not, drawn for one speed level.

    A generator: it yields each finished layer, so a caller can draw one layer, give the
    window a moment, and draw the next. Order: blades (blur disc and ghost blades), comets,
    airflow, top (fixed highlight and hub)."""
    tint = fan_tint(level, active)
    for paint in (
        lambda c: (draw_blur_disc(c, tint, level), draw_blades(c, 0.0, tint, level, baked=True)),
        lambda c: draw_comets(c, 0.0, tint, level),
        lambda c: draw_airflow(c, 0.35, tint, level),
        lambda c: (draw_sheen(c), draw_hub(c, 0.0, tint, mark=False)),
    ):
        surface, ctx = new_layer(width, height, scale)
        fan_space(ctx, width, height, mirror)
        paint(ctx)
        yield surface


def bake_rotor(width, height, scale, level, active, mirror):
    """All the layers at once: (blades, comets, airflow, top)."""
    return tuple(bake_rotor_steps(width, height, scale, level, active, mirror))


