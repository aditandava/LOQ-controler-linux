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


