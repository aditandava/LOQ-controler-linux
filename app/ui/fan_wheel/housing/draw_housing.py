def draw_housing(cr):
    """The still parts: shadow, rim, the groove for the speed line and the well."""
    import cairo
    for grow, alpha in ((8, 0.05), (5, 0.08), (2, 0.14)):  # soft shadow
        fan_circle(cr, 200, 203, 188 + grow)
        cr.set_source_rgba(0.0, 0.0, 0.0, alpha)
        cr.fill()
    fan_circle(cr, 200, 200, 188)
    cr.set_source(metal(((0.0, 0.50), (0.30, 0.17), (0.52, 0.30), (0.74, 0.10), (1.0, 0.24)),
                        66, 56, 334, 344))
    cr.fill()
    fan_circle(cr, 200, 200, 174)  # the step down into the groove, lit from the other side
    cr.set_source(metal(((0.0, 0.03), (0.55, 0.07), (1.0, 0.26)), 76, 66, 324, 334))
    cr.fill()
    fan_circle(cr, 200, 200, 171)
    cr.set_source_rgb(0.046, 0.050, 0.062)
    cr.fill()
    fan_circle(cr, 200, 200, 155)
    cr.set_source(metal(((0.0, 0.30), (0.5, 0.12), (1.0, 0.22)), 90, 80, 310, 320))
    cr.fill()
    well = cairo.RadialGradient(200, 200, 40, 200, 200, 152)
    well.add_color_stop_rgb(0.0, 0.075, 0.082, 0.102)
    well.add_color_stop_rgb(0.7, 0.032, 0.036, 0.048)
    well.add_color_stop_rgb(1.0, 0.008, 0.010, 0.016)
    fan_circle(cr, 200, 200, 152)
    cr.set_source(well)
    cr.fill()
    cr.set_line_width(1.2)
    for radius, alpha in ((187.3, 0.20), (155.0, 0.10)):  # fine highlights
        cr.new_path()
        cr.arc(200, 200, radius, math.pi * 0.95, math.pi * 1.65)
        cr.set_source_rgba(1.0, 1.0, 1.0, alpha)
        cr.stroke()
