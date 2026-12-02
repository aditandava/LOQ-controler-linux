# -------------------------------------------------------------- slim scrollbar: drawing

def scroll_pill(cr, x, y, width, length):
    radius = width / 2
    cr.new_sub_path()
    cr.arc(x + radius, y + radius, radius, math.pi, 2 * math.pi)
    cr.arc(x + radius, y + length - radius, radius, 0, math.pi)
    cr.close_path()


