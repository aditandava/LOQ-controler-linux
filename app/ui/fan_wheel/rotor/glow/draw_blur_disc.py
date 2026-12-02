def draw_blur_disc(cr, tint, level):
    """At high speed the blades melt into a faint, see-through disc."""
    if level <= 0.35:
        return
    fan_circle(cr, 200, 200, 101)
    cr.set_line_width(92)
    cr.set_source_rgba(*(0.45 + 0.20 * part for part in tint), 0.13 * ((level - 0.35) / 0.65) ** 1.3)
    cr.stroke()
