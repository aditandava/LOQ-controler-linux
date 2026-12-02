# --------------------------------------------------- fan rotor: speed line and blur disc

def draw_dial(cr, tint, level):
    """One thin line in the groove, three quarters of a circle at most: it grows with the
    speed and takes its colour."""
    start, sweep = math.pi * 0.75, math.pi * 1.5
    cr.save()
    cr.set_line_cap(1)  # round
    cr.new_path()
    cr.arc(200, 200, 163, start, start + sweep)
    cr.set_line_width(2)
    cr.set_source_rgba(0.60, 0.65, 0.78, 0.16)
    cr.stroke()
    if level > 0:
        end = start + sweep * level
        cr.new_path()
        cr.arc(200, 200, 163, start, end)
        cr.set_line_width(4.5)
        cr.set_source_rgba(*tint, 1.0)
        cr.stroke()
        fan_circle(cr, 200 + 163 * math.cos(end), 200 + 163 * math.sin(end), 4)
        cr.set_source_rgb(0.95, 0.97, 1.0)
        cr.fill()
    cr.restore()


