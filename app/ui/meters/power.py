# ------------------------------------------------------------ battery power waveform
# Three layers of waves scroll across the card like an oscilloscope. They get taller and move
# faster the more power is drawn, and a glowing dot rides the front wave near the right edge.
# Design box 340 x 110, but the waves are stretched over the whole width of the card.

POWER_MIDDLE = 78.0  # design height of the middle of the waves
POWER_PERIOD = 100.0  # design width after which a wave repeats (so it can scroll for ever)
POWER_WAVE_SECONDS = (9.0, 13.0, 17.0)  # seconds for each layer to scroll one period
POWER_WAVE_HEIGHT = (16.0, 12.0, 10.0)  # tallest swing of each layer, front to back
POWER_WAVE_CYCLES = ((2, 3), (3, 5), (4, 7))  # whole cycles per period of the two sines in a layer
POWER_HEAD_AT = 0.88  # the glowing dot sits this far across the card


def power_wave(index, x):
    """A smooth wave between -1 and 1 that repeats every POWER_PERIOD."""
    turn = 2 * math.pi * x / POWER_PERIOD
    slow, fast = POWER_WAVE_CYCLES[index]
    return 0.6 * math.sin(slow * turn + index) + 0.4 * math.sin(fast * turn + 2 * index + 1)


def power_amplitude(level, active):
    """How tall the waves are: a flat, quiet line with no reading, taller as the draw grows."""
    return 0.55 + 1.1 * meter_clamp(level) if active else 0.2


def power_points(index, width, scale, amplitude, flow):
    """The points of wave `index` across `width` pixels. `scale` turns design height into pixels."""
    shift = meter_phase(flow, POWER_WAVE_SECONDS[index]) * POWER_PERIOD
    points = []
    for step in range(0, int(width) + 4, 4):
        x = min(float(step), float(width))
        design = x * POWER_PERIOD / width
        height = amplitude * POWER_WAVE_HEIGHT[index] * power_wave(index, design + shift)
        points.append((x, (POWER_MIDDLE - height) * scale))
    return points


def draw_meter_power(cr, width, height, view):
    cr.save()
    scale = height / METER_BOX["power"][1]
    ink, active, clock = view.ink, view.active, view.clock
    light = METER_POWER_LIGHT if active else METER_NO_READING
    mid = METER_POWER if active else METER_NO_READING
    dark = METER_POWER_DARK if active else METER_NO_READING
    for line in (58, 78, 98):
        meter_line(cr, 0, line * scale, width, line * scale, (*ink, 0.10), 1, dash=(2, 6))
    amplitude = power_amplitude(view.level, active)
    cr.set_line_join(METER_ROUND)
    for index, color, alpha, weight in ((2, dark, 0.4, 1.5), (1, mid, 0.55, 1.5), (0, light, 1.0, 2.0)):
        points = power_points(index, width, scale, amplitude, view.flow)
        if index == 0:
            cr.new_path()
            meter_polyline(cr, points)
            cr.line_to(width, height)
            cr.line_to(0, height)
            cr.close_path()
            cr.set_source_rgba(*mid, 0.10)
            cr.fill()
        cr.new_path()
        meter_polyline(cr, points)
        cr.set_line_width(weight)
        cr.set_source_rgba(*color, alpha)
        cr.stroke()
    if active:
        x = width * POWER_HEAD_AT
        shift = meter_phase(view.flow, POWER_WAVE_SECONDS[0]) * POWER_PERIOD
        y = (POWER_MIDDLE - amplitude * POWER_WAVE_HEIGHT[0]
             * power_wave(0, x * POWER_PERIOD / width + shift)) * scale
        meter_line(cr, x, 40 * scale, x, 106 * scale, (*ink, 0.20), 1, dash=(2, 4))
        pulse = meter_phase(clock, 2.4)
        meter_ring(cr, x, y, 3.5 * (1 + 1.6 * pulse), (*light, 0.6 * (1 - pulse)), 1)
        meter_dot(cr, x, y, 3.5, (*light, 1.0))
    cr.restore()


