def draw_blades(cr, angle, tint, level, baked=False):
    """Fifteen slender metal blades. The light stands still at the top left, so each blade
    brightens as it passes under it. They soften as the fan speeds up.

    A fast fan also gets a ghost trail: fainter copies just behind the blades, close
    enough together to melt into a blur.

    `baked` is for a picture that is drawn once and then only rotated: the light cannot
    follow the turn there, so every blade gets the same middle shade and the fixed
    highlight comes from draw_sheen() on top."""
    def point(radius, turn):
        return radius * math.cos(turn), radius * math.sin(turn)

    root, tip = point(55, 0.0), point(147, -0.62)
    front = (*point(88, 0.02), *point(122, -0.24), *tip)
    x, y, radius, begin, end, rising = blade_back(point(147, -0.44), point(101, 0.11), point(55, 0.34))
    gap = 2 * math.pi / FAN_BLADES

    def blades(turn, alpha, lit):
        cr.save()
        cr.translate(200, 200)
        cr.rotate(turn)
        for index in range(FAN_BLADES):
            cr.rotate(gap)
            # how much this blade faces the light, 0 to 1
            facing = 0.62 if baked else 0.5 + 0.5 * math.cos(turn + (index + 1) * gap - math.pi * 1.25)
            light = 0.17 + 0.37 * facing ** 2
            body = tuple(light * 0.95 + 0.05 * colour for colour in tint)
            cr.new_path()
            cr.move_to(*root)
            cr.curve_to(*front)  # front edge
            cr.arc(0, 0, 147, -0.62, -0.44)  # tip
            (cr.arc if rising else cr.arc_negative)(x, y, radius, begin, end)  # back edge
            cr.close_path()
            cr.set_source_rgba(*body, alpha)
            if lit:
                cr.fill_preserve()
                cr.set_line_width(1.1)
                cr.set_source_rgba(0.86, 0.90, 1.0, alpha * (0.10 + 0.38 * facing ** 3))
                cr.stroke()
            else:
                cr.fill()
        cr.restore()

    if level > 0.05:
        ghosts = 6 if baked else 3  # a baked picture costs nothing to draw, so it can be smoother
        trail = (0.03 + 0.045 * level) * 3 / ghosts
        for ghost in range(ghosts, 0, -1):
            blades(angle - ghost * trail, (0.12 + 0.24 * level) * (1 - ghost / (ghosts + 1)), False)
    blades(angle, 0.98 - 0.30 * level, True)
