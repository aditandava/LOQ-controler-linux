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


