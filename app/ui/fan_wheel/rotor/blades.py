# -------------------------------------------------------------------- fan rotor: blades

def draw_blades(cr, angle, tint, level):
    """Thin curved blades and the rim that joins their tips. They fade as the fan speeds up.

    A fast fan also gets a ghost trail: three fainter copies just behind the blades, close
    enough together to melt into a blur."""
    def point(radius, turn):
        return radius * math.cos(turn), radius * math.sin(turn)

    start, bend, tip = (62.0, 0.0), point(108, -0.08), point(143, -0.36)
    # the same curve as a quadratic through `bend`, written as the cubic that Cairo draws
    first = tuple(s + 2 / 3 * (b - s) for s, b in zip(start, bend))
    second = tuple(t + 2 / 3 * (b - t) for t, b in zip(tip, bend))

    def blades(turn, alpha):
        cr.save()
        cr.translate(200, 200)
        cr.rotate(turn)
        cr.set_line_width(5)
        cr.set_line_cap(1)  # round
        cr.set_source_rgba(*tint, alpha)
        cr.new_path()
        for _ in range(FAN_BLADES):
            cr.rotate(2 * math.pi / FAN_BLADES)
            cr.move_to(*start)
            cr.curve_to(*first, *second, *tip)
        cr.stroke()
        cr.restore()

    if level > 0.05:
        gap = 0.03 + 0.03 * level
        for ghost in (3, 2, 1):
            blades(angle - ghost * gap, (0.12 + 0.28 * level) * (1 - ghost / 4))
    blades(angle, 0.95 - 0.45 * level)
    fan_circle(cr, 200, 200, 145)
    cr.set_line_width(3)
    cr.set_source_rgba(*tint, 0.55)
    cr.stroke()


