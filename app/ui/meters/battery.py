# ---------------------------------------------------------------------- battery cells
# Ten cells in a battery frame. A soft light moves through the charged ones, faster while
# charging, and the cells turn amber and then red as the charge runs low. A small marker
# bobs under the frame at the charge level. Design box 160 x 135.

BATTERY_CELLS = 10
BATTERY_BOLT = ((130, 20), (122, 33), (128, 33), (124, 44), (134, 29), (128, 29))  # shown while charging


def draw_meter_battery(cr, width, height, view):
    cr.save()
    meter_space(cr, width, height, METER_BOX["battery"])
    ink, level, active, clock = view.ink, view.level, view.active, view.clock
    base = battery_tint(level) if active else METER_NO_READING
    bright = meter_mix(base, (1.0, 1.0, 1.0), 0.25)
    if active:
        meter_rounded(cr, 10, 46, 132, 66, 16)
        cr.set_source_rgba(*base, 0.03 + 0.07 * meter_bump(meter_phase(clock, 4.0)))
        cr.fill()
    meter_rounded(cr, 14, 50, 124, 58, 12)
    cr.set_source_rgba(*ink, 0.05)
    cr.fill_preserve()
    cr.set_line_width(1.5)
    cr.set_source_rgba(*ink, 0.25)
    cr.stroke()
    meter_rounded(cr, 141, 67, 6, 24, 3)
    cr.set_source_rgba(*ink, 0.25)
    cr.fill()
    period, spacing = (1.6, 0.1) if view.charging else (3.2, 0.2)
    for cell in range(BATTERY_CELLS):
        filled = meter_clamp(level * BATTERY_CELLS - cell) if active else 0.0
        meter_rounded(cr, 21 + cell * 11.2, 57, 9.2, 44, 3)
        if filled <= 0:
            cr.set_source_rgba(*ink, 0.10)
        else:
            color = meter_mix(base, bright, cell / (BATTERY_CELLS - 1))
            if filled >= 1:  # a full cell breathes; the light reaches each one a little later
                alpha = 0.5 + 0.5 * meter_bump(meter_phase(clock, period, cell * spacing))
            else:
                alpha = 0.15 + 0.35 * filled
            cr.set_source_rgba(*color, alpha)
        cr.fill()
    if active:
        bob = -1.5 * math.sin(2 * math.pi * meter_phase(clock, 3.0))
        x = 21 + 110 * meter_clamp(level)
        cr.new_path()
        cr.move_to(x - 4, 120 + bob)
        cr.line_to(x + 4, 120 + bob)
        cr.line_to(x, 113 + bob)
        cr.close_path()
        cr.set_source_rgba(*bright, 1.0)
        cr.fill()
    if active and view.charging:
        cr.new_path()
        meter_polyline(cr, BATTERY_BOLT)
        cr.close_path()
        cr.set_source_rgba(*bright, 0.55 + 0.45 * meter_bump(meter_phase(clock, 1.6)))
        cr.fill()
    cr.restore()


