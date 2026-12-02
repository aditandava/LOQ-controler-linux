# --------------------------------------------------- Off / Light / Dark: drawing

MODE_PAD = 4  # space between the track and the pill


def pill_path(cr, x, y, width, height):
    radius = height / 2
    cr.new_sub_path()
    cr.arc(x + width - radius, y + radius, radius, -math.pi / 2, math.pi / 2)
    cr.arc(x + radius, y + radius, radius, math.pi / 2, 3 * math.pi / 2)
    cr.close_path()


def draw_mode_labels(cr, segment, height, position, ink):
    """Icon and name in the middle of every segment, all in one colour."""
    cr.set_source_rgb(*ink)
    for i, (mode, name) in enumerate(HYDE_MODE_OPTS):
        wide = cr.text_extents(name).x_advance
        x = MODE_PAD + segment * (i + 0.5) - (wide + 22) / 2
        draw_mode_icon(cr, mode, x + 7, height / 2, max(0.0, 1 - abs(position - i)))
        cr.move_to(x + 22, height / 2 + 4.8)
        cr.show_text(name)
    cr.new_path()


