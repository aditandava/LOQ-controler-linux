def paint_fan(cr, parts, width, height, angle, streak, flow, level, active, mirror):
    """One picture of a fan from baked layers, plus the two things that change every frame:
    the speed line and the dot on the hub. `parts` is (housing, blades, comets, airflow, top)."""
    housing, blades, comets, airflow, top = parts
    tint = fan_tint(level, active)
    sign = -1 if mirror else 1  # a mirrored fan turns the other way round
    cr.set_source_surface(housing, 0, 0)
    cr.paint()
    cr.save()  # the speed line: three strokes, cheap enough to draw live
    fan_space(cr, width, height, mirror)
    draw_dial(cr, tint, level)
    cr.restore()
    paint_turned(cr, blades, width, height, sign * angle)
    if level > 0.15:
        paint_turned(cr, comets, width, height, sign * streak * 0.5)
    if level > 0.05:
        paint_turned(cr, airflow, width, height, sign * flow * 2 * math.pi)
    cr.set_source_surface(top, 0, 0)
    cr.paint()
    cr.save()
    fan_space(cr, width, height, mirror)
    draw_hub_mark(cr, angle, tint)
    cr.restore()
