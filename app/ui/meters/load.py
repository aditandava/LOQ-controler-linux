# ----------------------------------------------------------------- CPU load rings
# A dotted ring and a dashed ring turn slowly in opposite ways, an arc shows the load and a
# ring of soft bars breathes in the middle. Design box 160 x 135, centre (80, 72).

LOAD_BARS = 28


def draw_meter_load(cr, width, height, view):
    cr.save()
    meter_space(cr, width, height, METER_BOX["load"])
    ink, level, active, clock = view.ink, view.level, view.active, view.clock
    tint = METER_LOAD if active else METER_NO_READING
    light = METER_LOAD_LIGHT if active else METER_NO_READING
    cr.save()
    cr.translate(80, 72)
    cr.rotate(clock * 2 * math.pi / 70)  # the dotted outer ring, clockwise
    meter_ring(cr, 0, 0, 58, (*ink, 0.22), 1.5, dash=(1, 6))
    cr.rotate(-clock * 2 * math.pi * (1 / 70 + 1 / 45))  # the dashed ring, the other way
    meter_ring(cr, 0, 0, 44, (*tint, 0.4), 1, dash=(26, 10, 6, 10))
    cr.restore()
    meter_ring(cr, 80, 72, 51, (*ink, 0.10), 4)
    if active and level > 0.004:
        cr.save()
        cr.new_path()
        cr.arc(80, 72, 51, -math.pi / 2, -math.pi / 2 + level * 2 * math.pi)
        cr.set_line_width(4)
        cr.set_line_cap(METER_ROUND)
        cr.set_source_rgba(*tint, 1.0)
        cr.stroke()
        cr.restore()
    cr.save()
    cr.translate(80, 72)
    cr.rotate(clock * 2 * math.pi / 50)
    cr.new_path()
    for bar in range(LOAD_BARS):
        turn = 2 * math.pi * bar / LOAD_BARS
        swell = 0.5 + 0.25 * math.sin(clock * 0.9 + bar * 0.5) + 0.25 * math.sin(clock * 1.4 - bar * 0.9)
        end = 27 + (4 + 14 * level) * swell
        cr.move_to(24 * math.cos(turn), 24 * math.sin(turn))
        cr.line_to(end * math.cos(turn), end * math.sin(turn))
    cr.set_line_width(2.2)
    cr.set_line_cap(METER_ROUND)
    cr.set_source_rgba(*light, 0.9 if active else 0.4)
    cr.stroke()
    cr.restore()
    cr.restore()


