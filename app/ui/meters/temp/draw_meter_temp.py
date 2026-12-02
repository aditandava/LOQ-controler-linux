def draw_meter_temp(cr, width, height, view):
    cr.save()
    meter_space(cr, width, height, METER_BOX["temp"])
    ink, level, active = view.ink, view.level, view.active
    tint = meter_ramp(METER_TEMP_STOPS, level) if active else METER_NO_READING
    meter_ring(cr, 80, 72, 40, (*ink, 0.10), 1)
    if active:
        pulse = meter_phase(view.clock, 3.4)
        meter_ring(cr, 80, 72, 28 * (1 + 0.7 * pulse), (*tint, 0.5 * (1 - pulse)), 1)
        cr.save()
        meter_circle(cr, 80, 72, 40)
        cr.clip()
        for x, seconds, delay, size in TEMP_EMBERS:
            rise = meter_phase(view.clock, seconds, delay)
            meter_dot(cr, x, 108 - 70 * rise, size, (*tint, 0.8 * meter_rise(rise)))
        cr.restore()
    for tick in range(TEMP_TICKS):
        turn = math.radians(TEMP_START + tick * TEMP_SWEEP / (TEMP_TICKS - 1))
        near = 46 if tick % 4 == 0 else 50
        cos, sin = math.cos(turn), math.sin(turn)
        ends = (80 + cos * near, 72 + sin * near, 80 + cos * 58, 72 + sin * 58)
        meter_line(cr, *ends, (*ink, 0.14), 2)
        lit = meter_clamp(level * (TEMP_TICKS - 1) - tick + 0.5) if active else 0.0
        if lit > 0:  # the ticks fade on one after the other as the level eases up
            color = meter_ramp(METER_TEMP_STOPS, tick / (TEMP_TICKS - 1))
            meter_line(cr, *ends, (*color, lit), 2)
    if active:
        turn = math.radians(TEMP_START + level * TEMP_SWEEP)
        meter_line(cr, 80 + 43 * math.cos(turn), 72 + 43 * math.sin(turn),
                   80 + 63 * math.cos(turn), 72 + 63 * math.sin(turn), (*ink, 0.95), 2.5)
    cr.restore()


