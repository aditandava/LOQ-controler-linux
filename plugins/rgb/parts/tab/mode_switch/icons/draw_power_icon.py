# ----------------------------------------------------- Off / Light / Dark: icons
# Each icon is drawn around (0, 0). `amount` is how far the pill has reached it (0 to 1).


def draw_power_icon(cr, r, amount):
    gap = 0.75
    cr.new_sub_path()
    cr.arc(0, 0.6, r * 0.85, -math.pi / 2 + gap, 3 * math.pi / 2 - gap)
    cr.stroke()
    cr.move_to(0, -r)
    cr.line_to(0, -r * 0.1)
    cr.stroke()


def draw_sun_icon(cr, r, amount):
    cr.rotate((amount - 1) * math.pi / 2)  # the rays turn into place
    cr.new_sub_path()
    cr.arc(0, 0, r * 0.42, 0, 2 * math.pi)
    cr.fill()
    for i in range(8):
        a = i * math.pi / 4
        cr.move_to(math.cos(a) * r * 0.72, math.sin(a) * r * 0.72)
        cr.line_to(math.cos(a) * r * 1.05, math.sin(a) * r * 1.05)
        cr.stroke()


