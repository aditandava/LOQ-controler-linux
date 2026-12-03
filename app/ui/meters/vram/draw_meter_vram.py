def draw_meter_vram(cr, width, height, view):
    cr.save()
    meter_space(cr, width, height, METER_BOX["vram"])
    ink, level, active = view.ink, view.level, view.active
    clock, flow = view.clock, view.flow
    tint = METER_VRAM if active else METER_NO_READING
    light = METER_VRAM_LIGHT if active else METER_NO_READING
    deep = METER_VRAM_DEEP if active else METER_NO_READING
    step_span = 2 * math.pi / VRAM_SEGMENTS
    gap = 0.07
    scan = meter_phase(clock, 2.6) * VRAM_SEGMENTS if active else -10.0
    for idx in range(VRAM_SEGMENTS):
        a0 = -math.pi / 2 + idx * step_span + gap / 2
        a1 = a0 + step_span - gap
        cr.new_path()
        cr.arc(80, 72, 54, a0, a1)
        cr.set_line_width(4.0)
        cr.set_line_cap(METER_ROUND)
        cr.set_source_rgba(*ink, 0.11)
        cr.stroke()
        filled = meter_clamp(level * VRAM_SEGMENTS - idx) if active else 0.0
        if filled > 0.01:
            dist = min(abs(idx - scan), VRAM_SEGMENTS - abs(idx - scan))
            wave = max(0.0, 1.0 - dist / 3.0)
            cr.new_path()
            cr.arc(80, 72, 54, a0, a0 + (a1 - a0) * filled)
            cr.set_line_width(4.0)
            cr.set_line_cap(METER_ROUND)
            cr.set_source_rgba(*meter_mix(tint, light, 0.3 + 0.7 * wave), 0.5 + 0.5 * filled)
            cr.stroke()
    cr.save()
    cr.new_path()
    cr.arc(80, 72, 46, 0, 2 * math.pi)
    cr.clip()
    wobble = active and 0.02 < level < 0.98  # the top of the fill ripples
    quiet, lit_cells = [], []
    for row in range(VRAM_ROWS):
        for col in range(VRAM_COLS):
            x = 80 + (col - (VRAM_COLS - 1) / 2) * VRAM_PITCH - VRAM_CELL / 2
            y = 72 + (row - (VRAM_ROWS - 1) / 2) * VRAM_PITCH - VRAM_CELL / 2
            surface = level * VRAM_ROWS + (0.5 * math.sin(col * 0.85 - clock * 2.4) if wobble else 0.0)
            below = VRAM_ROWS - 1 - row  # cells from the bottom
            lit = meter_clamp(surface - below) if active else 0.0
            if lit <= 0.01:
                quiet.append((x, y))
            else:
                lit_cells.append((x, y, lit, surface - below, row, col))
    cr.new_path()
    for x, y in quiet:
        vram_cell_path(cr, x, y)
    cr.set_source_rgba(*ink, 0.07)
    cr.fill()
    for x, y, lit, depth, row, col in lit_cells:
        edge = meter_clamp(1.0 - abs(depth - 0.5) / 1.1)
        blink = 1.0 if (lit > 0.5 and vram_hash(row * 31 + col * 17 + int(clock * 2.5) * 101) > 0.93) else 0.0
        cr.new_path()
        vram_cell_path(cr, x, y)
        cr.set_source_rgba(*meter_mix(tint, light, meter_clamp(0.12 + 0.6 * edge + 0.8 * blink)),
                           meter_clamp(lit * (0.5 + 0.38 * edge) + 0.15 * blink))
        cr.fill()
    cr.restore()
    meter_ring(cr, 80, 72, 46.5, (*ink, 0.14), 1.0)
    cr.save()
    cr.translate(80, 72)
    cr.rotate(-flow * 2 * math.pi / 46)
    meter_ring(cr, 0, 0, 61, (*deep, 0.55 if active else 0.22), 1.4, dash=(0.5, 8))
    cr.restore()
    if active:
        for packet in range(3):
            ang = -math.pi / 2 + flow * 2 * math.pi / 9 + packet * 2 * math.pi / 3
            meter_dot(cr, 80 + 61 * math.cos(ang), 72 + 61 * math.sin(ang), 2.2, (*light, 0.85))
    cr.restore()
