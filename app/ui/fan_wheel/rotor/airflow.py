# ------------------------------------------------------------------ fan rotor: airflow

def draw_airflow(cr, flow, tint, level):
    """Fine threads of air that spiral from the middle out to the rim. A faster fan makes them
    stronger and thicker."""
    if level <= 0.05:
        return
    cr.save()
    cr.translate(200, 200)
    cr.set_line_cap(0)  # butt: the pieces join without beads
    streams, parts, tail = 5, 12, 0.7
    light = fan_light(tint, 0.45)

    def point(along, stream):
        turn = stream * 2 * math.pi / streams + 2.4 * along
        radius = 56 + 92 * along
        return radius * math.cos(turn), radius * math.sin(turn)

    for stream in range(streams):
        head = (flow + (stream * 3 % streams) / streams) % 1.0 * (1 + tail)
        for part in range(parts):
            low = max(0.0, head - tail + tail * part / parts)
            high = min(1.0, head - tail + tail * (part + 1) / parts)
            if high <= low:
                continue
            middle = (low + high) / 2
            cr.new_path()
            cr.move_to(*point(low, stream))
            cr.line_to(*point(middle, stream))
            cr.line_to(*point(high, stream))
            strength = (part + 1) / parts
            cr.set_line_width(0.6 + (1.2 + 1.2 * level) * strength)
            cr.set_source_rgba(*light, (0.40 + 0.45 * level) * strength * math.sin(math.pi * middle) ** 0.7)
            cr.stroke()
    cr.restore()
