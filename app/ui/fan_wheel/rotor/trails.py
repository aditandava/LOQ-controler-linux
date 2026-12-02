# --------------------------------------------------------- fan rotor: moving reflection

def draw_comets(cr, turn, tint, level):
    """Two faint reflections that glide around the rim of the well."""
    if level <= 0.15:
        return
    cr.save()
    cr.translate(200, 200)
    cr.set_line_width(1.5)
    cr.set_line_cap(0)  # butt: the pieces join without beads
    for comet in range(2):  # opposite each other: no jump when `turn` starts again
        begin = turn + comet * math.pi
        for part in range(10):  # brightest in the middle
            cr.new_path()
            cr.arc(0, 0, 150, begin + part * 0.09, begin + (part + 1) * 0.09)
            cr.set_source_rgba(*fan_light(tint, 0.6), 0.5 * level * math.sin(math.pi * (part + 0.5) / 10))
            cr.stroke()
    cr.restore()
