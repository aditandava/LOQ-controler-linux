def draw_gpu_die(cr, view, tint, light, deep):
    """A chip die inside a load ring, in the design box. The cores light up one by one as the
    load grows, a soft shimmer sweeps across them, and pulses run in along the pins."""
    ink, level, active = view.ink, view.level, view.active
    clock, flow = view.clock, view.flow
    meter_ring(cr, 80, 72, 54, (*ink, 0.10), 4.0)
    if active and level > 0.004:
        end_ang = -math.pi / 2 + level * 2 * math.pi
        cr.new_path()
        cr.arc(80, 72, 54, -math.pi / 2, end_ang)
        cr.set_line_width(4.0)
        cr.set_line_cap(METER_ROUND)
        cr.set_source_rgba(*tint, 1.0)
        cr.stroke()
        meter_dot(cr, 80 + 54 * math.cos(end_ang), 72 + 54 * math.sin(end_ang), 3.2, (*light, 0.95))
    cr.save()
    cr.translate(80, 72)
    cr.rotate(flow * 2 * math.pi / 40)
    meter_ring(cr, 0, 0, 61, (*ink, 0.22), 1.4, dash=(0.5, 8))  # a ring of slow dots
    cr.restore()
    meter_rounded(cr, 49, 41, 62, 62, 8)
    cr.set_source_rgba(*deep, 0.14 if active else 0.08)
    cr.fill_preserve()
    cr.set_line_width(1.4)
    cr.set_source_rgba(*ink, 0.30)
    cr.stroke()
    for side in range(4):
        cr.save()
        cr.translate(80, 72)
        cr.rotate(side * math.pi / 2)
        for pin in range(4):
            x = -18 + pin * 12
            meter_line(cr, x, -31, x, -37, (*ink, 0.26), 1.4)
            if active:
                phase = meter_phase(clock * (0.6 + level), 1.7, pin * 0.27 + side * 0.11)
                meter_dot(cr, x, -42 + 9 * phase, 1.3,
                          (*light, meter_bump(phase) * (0.25 + 0.75 * level)))
        cr.restore()
    sweep = meter_phase(clock, 2.8) * 9 - 1.5
    for col, row, rank in GPU_CORES:
        lit = meter_clamp(level * 16 - rank) if active else 0.0
        meter_rounded(cr, 80 - 22.75 + col * GPU_CORE_PITCH, 72 - 22.75 + row * GPU_CORE_PITCH,
                      GPU_CORE_SIZE, GPU_CORE_SIZE, 2.4)
        if lit <= 0.01:
            cr.set_source_rgba(*ink, 0.09)
        else:
            glow = max(0.0, 1.0 - abs(col + row - sweep) / 1.8)
            flicker = 0.14 * math.sin(clock * 4 + rank * 2.3) if level > 0.6 else 0.0
            cr.set_source_rgba(*meter_mix(tint, light, 0.2 + 0.8 * glow),
                               meter_clamp(lit * (0.62 + 0.38 * glow) + flicker))
        cr.fill()
