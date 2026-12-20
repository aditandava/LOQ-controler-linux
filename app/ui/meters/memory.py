# ---------------------------------------------------------------- memory wave circle
# A circle fills with two layers of slow waves, bubbles rise through the water and a dot
# orbits outside. Design box 160 x 135, centre (80, 72), water radius 36.

MEMORY_BUBBLES = ((66, 4.0, 0.0, 1.8), (90, 5.0, 1.5, 1.4), (78, 4.5, 2.8, 1.6), (98, 5.5, 0.8, 1.2))  # x, seconds, delay, size


def memory_surface(fill):
    """Height of the water for a memory fill between 0 and 1."""
    return 108 - 72 * meter_clamp(fill)


def memory_wave(x, level, shift):
    return level - 3 * math.sin(2 * math.pi * (x + shift) / 40)


def memory_line(level, shift):
    """The points of a wave across the water, left to right."""
    return [(x, memory_wave(x, level, shift)) for x in range(40, 121, 2)]


def draw_meter_memory(cr, width, height, view):
    cr.save()
    meter_space(cr, width, height, METER_BOX["memory"])
    ink, active, clock = view.ink, view.active, view.clock
    deep = METER_MEMORY_DEEP if active else METER_NO_READING
    water = METER_MEMORY if active else METER_NO_READING
    foam = METER_MEMORY_SURFACE if active else METER_NO_READING
    meter_ring(cr, 80, 72, 52, (*ink, 0.12), 1, dash=(1, 5))
    if active:
        turn = clock * 2 * math.pi / 16
        pulse = meter_phase(clock, 2.8)
        x, y = 80 + 52 * math.cos(turn), 72 + 52 * math.sin(turn)
        meter_dot(cr, x, y, 3, (*METER_MEMORY_LIGHT, 1.0))
        meter_ring(cr, x, y, 3 * (1 + 1.6 * pulse), (*METER_MEMORY_LIGHT, 0.6 * (1 - pulse)), 1)
        meter_dot(cr, 160 - x, 144 - y, 2, (*METER_MEMORY_DEEP, 0.7))
    surface = memory_surface(view.level)
    cr.save()
    meter_circle(cr, 80, 72, 36)
    cr.clip()
    for level, shift, color, alpha in ((surface + 4, -clock * 40 / 9, deep, 0.45),
                                       (surface, clock * 40 / 6, water, 1.0)):
        cr.new_path()
        meter_polyline(cr, memory_line(level, shift))
        cr.line_to(120, 112)
        cr.line_to(40, 112)
        cr.close_path()
        cr.set_source_rgba(*color, alpha)
        cr.fill()
    cr.new_path()
    meter_polyline(cr, memory_line(surface, clock * 40 / 6))
    cr.set_line_width(1.5)
    cr.set_line_join(METER_ROUND)
    cr.set_source_rgba(*foam, 1.0)
    cr.stroke()
    if active:
        for x, seconds, delay, size in MEMORY_BUBBLES:
            rise = meter_phase(clock, seconds, delay)
            sway = 1.5 * math.sin(clock * 1.3 + x)
            meter_dot(cr, x + sway, surface + 36 - 48 * rise, size, (1.0, 1.0, 1.0, 0.7 * meter_rise(rise)))
    cr.restore()
    meter_ring(cr, 80, 72, 40, (*ink, 0.22), 1.5)
    cr.restore()


