# -------------------------------------------------------- fan rotor: glow and blur disc

def draw_glow(cr, tint, level):
    """The coloured ring around the inlet. It glows wider and brighter on a fast fan."""
    spread = 5 + 16 * level
    for step in (4, 3, 2, 1):  # soft glow: wide faint rings under narrower ones
        fan_circle(cr, 200, 200, 157)
        cr.set_line_width(3 + spread * step / 4)
        cr.set_source_rgba(*tint, 0.04 + 0.07 * level)
        cr.stroke()
    fan_circle(cr, 200, 200, 157)
    cr.set_line_width(3)
    cr.set_source_rgba(*tint, 0.35 + 0.65 * level)
    cr.stroke()


def draw_blur_disc(cr, tint, level):
    """At high speed the blades melt into a soft, see-through disc."""
    if level <= 0.35:
        return
    fan_circle(cr, 200, 200, 103.5)
    cr.set_line_width(83)
    cr.set_source_rgba(*tint, 0.16 * ((level - 0.35) / 0.65) ** 1.3)
    cr.stroke()


