def draw_hub_mark(cr, angle, tint):
    """The small dot on the hub that shows the turn. The only part of the hub drawn live."""
    fan_circle(cr, 200 + 36 * math.cos(angle), 200 + 36 * math.sin(angle), 2.6)
    cr.set_source_rgb(*tint)
    cr.fill()


def draw_sheen(cr):
    """A soft fixed highlight over the blades, top left. The blades turn under it, so they
    seem to catch the light, but it costs one picture drawn once."""
    import cairo
    cr.save()
    fan_circle(cr, 200, 200, 150)
    cr.clip()
    light = cairo.LinearGradient(110, 70, 270, 250)
    light.add_color_stop_rgba(0.0, 0.86, 0.90, 1.0, 0.16)
    light.add_color_stop_rgba(0.35, 0.86, 0.90, 1.0, 0.04)
    light.add_color_stop_rgba(0.6, 0.0, 0.0, 0.0, 0.0)
    light.add_color_stop_rgba(1.0, 0.0, 0.0, 0.0, 0.22)
    cr.set_source(light)
    cr.paint()
    cr.restore()
