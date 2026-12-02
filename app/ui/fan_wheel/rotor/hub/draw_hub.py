# ----------------------------------------------------------------------- fan rotor: hub

def draw_hub(cr, angle, tint, mark=True):
    """A polished metal cap with fine brushed rings, then the glass over the whole fan."""
    import cairo
    fan_circle(cr, 200, 203, 59)  # shadow on the blades
    cr.set_source_rgba(0.0, 0.0, 0.0, 0.45)
    cr.fill()
    fan_circle(cr, 200, 200, 56)
    cr.set_source(metal(((0.0, 0.58), (0.45, 0.17), (1.0, 0.07)), 163, 158, 240, 245))
    cr.fill()
    fan_circle(cr, 200, 200, 49)
    cr.set_source(metal(((0.0, 0.10), (0.30, 0.34), (0.52, 0.13), (0.75, 0.28), (1.0, 0.09)),
                        158, 172, 242, 228))
    cr.fill()
    cr.set_line_width(0.8)
    for radius in range(12, 49, 4):  # brushed rings
        fan_circle(cr, 200, 200, radius)
        cr.set_source_rgba(1.0, 1.0, 1.0, 0.055)
        cr.stroke()
    if mark:
        draw_hub_mark(cr, angle, tint)
    glass = cairo.LinearGradient(90, 70, 250, 270)
    glass.add_color_stop_rgba(0.0, 1.0, 1.0, 1.0, 0.085)
    glass.add_color_stop_rgba(0.55, 1.0, 1.0, 1.0, 0.012)
    glass.add_color_stop_rgba(1.0, 1.0, 1.0, 1.0, 0.0)
    fan_circle(cr, 200, 200, 152)
    cr.set_source(glass)
    cr.fill()


