# ----------------------------------------------------------------------- fan rotor: hub

def draw_hub(cr, angle, tint):
    """The metal hub with its coloured ring and a dot that shows the rotation."""
    import cairo
    metal = cairo.RadialGradient(178, 176, 6, 200, 200, 64)
    metal.add_color_stop_rgb(0.0, 0.349, 0.376, 0.435)
    metal.add_color_stop_rgb(1.0, 0.090, 0.102, 0.133)
    fan_circle(cr, 200, 200, 63)
    cr.set_source(metal)
    cr.fill()
    fan_circle(cr, 200, 200, 47)
    cr.set_line_width(4)
    cr.set_source_rgba(*tint, 0.9)
    cr.stroke()
    fan_circle(cr, 200 + 30 * math.cos(angle), 200 + 30 * math.sin(angle), 5)
    cr.set_source_rgba(*tint, 1.0)
    cr.fill()
    fan_circle(cr, 200, 200, 13)
    cr.set_source_rgb(0.043, 0.051, 0.071)
    cr.fill()


