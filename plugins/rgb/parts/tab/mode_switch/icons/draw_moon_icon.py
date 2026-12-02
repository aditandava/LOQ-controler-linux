def draw_moon_icon(cr, r, amount):
    cr.rotate((1 - amount) * -1.1)  # the crescent swings into place
    dx, dy, cut = r * 0.58, -r * 0.42, r * 0.82
    d, towards = math.hypot(dx, dy), math.atan2(dy, dx)
    outer = math.acos((r * r + d * d - cut * cut) / (2 * r * d))
    inner = math.acos((cut * cut + d * d - r * r) / (2 * cut * d))
    back = towards + math.pi
    cr.new_sub_path()
    cr.arc(0, 0, r, towards + outer, towards - outer + 2 * math.pi)
    cr.arc_negative(dx, dy, cut, back + inner, back - inner)
    cr.close_path()
    cr.fill()


def draw_mode_icon(cr, mode, x, y, amount):
    cr.save()
    cr.translate(x, y)
    pop = 1 + 0.22 * math.sin(math.pi * amount)
    cr.scale(pop, pop)
    cr.set_line_width(1.8)
    cr.set_line_cap(1)  # round
    {"off": draw_power_icon, "light": draw_sun_icon, "dark": draw_moon_icon}[mode](cr, 7.0, amount)
    cr.restore()
