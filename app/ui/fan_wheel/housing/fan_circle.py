# ------------------------------------------------------------------ fan body
# A fan on a 400 x 400 area, centred on 200, 200: a machined metal rim around a deep well.

def fan_circle(cr, x, y, radius):
    cr.new_path()
    cr.arc(x, y, radius, 0, 2 * math.pi)


def metal(stops, x0, y0, x1, y1):
    """Brushed metal: a straight gradient through (position, brightness) stops."""
    import cairo
    shade = cairo.LinearGradient(x0, y0, x1, y1)
    for at, light in stops:
        shade.add_color_stop_rgb(at, light * 0.94, light * 0.98, light * 1.08)
    return shade


