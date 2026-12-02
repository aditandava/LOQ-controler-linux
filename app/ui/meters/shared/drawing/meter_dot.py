def meter_dot(cr, x, y, radius, color):
    meter_circle(cr, x, y, radius)
    cr.set_source_rgba(*color)
    cr.fill()


def meter_line(cr, x1, y1, x2, y2, color, width, dash=None):
    cr.save()
    cr.new_path()
    cr.move_to(x1, y1)
    cr.line_to(x2, y2)
    cr.set_line_width(width)
    cr.set_line_cap(METER_ROUND)
    if dash:
        cr.set_dash(list(dash))
    cr.set_source_rgba(*color)
    cr.stroke()
    cr.restore()


def meter_polyline(cr, points):
    """Adds the points to the current path as one line (call new_path first)."""
    for index, (x, y) in enumerate(points):
        (cr.line_to if index else cr.move_to)(x, y)


