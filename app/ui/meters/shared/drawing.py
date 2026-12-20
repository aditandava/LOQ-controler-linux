# -------------------------------------------------------------- meters: drawing helpers

def meter_space(cr, width, height, box):
    """Moves and scales `cr` so that the design box fills the middle of the area."""
    scale = min(width / box[0], height / box[1])
    cr.translate((width - box[0] * scale) / 2, (height - box[1] * scale) / 2)
    cr.scale(scale, scale)


def meter_circle(cr, x, y, radius):
    cr.new_path()
    cr.arc(x, y, radius, 0, 2 * math.pi)


def meter_ring(cr, x, y, radius, color, width, dash=None):
    cr.save()
    meter_circle(cr, x, y, radius)
    cr.set_line_width(width)
    if dash:
        cr.set_dash(list(dash))
        cr.set_line_cap(METER_ROUND)  # a short dash with round ends is a dot
    cr.set_source_rgba(*color)
    cr.stroke()
    cr.restore()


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


def meter_rounded(cr, x, y, width, height, radius):
    """Adds a rounded rectangle as a fresh path."""
    cr.new_path()
    cr.arc(x + width - radius, y + radius, radius, -math.pi / 2, 0)
    cr.arc(x + width - radius, y + height - radius, radius, 0, math.pi / 2)
    cr.arc(x + radius, y + height - radius, radius, math.pi / 2, math.pi)
    cr.arc(x + radius, y + radius, radius, math.pi, 3 * math.pi / 2)
    cr.close_path()


