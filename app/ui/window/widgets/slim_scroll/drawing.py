# -------------------------------------------------------------- slim scrollbar: drawing

def scroll_pill(cr, x, y, width, length):
    radius = width / 2
    cr.new_sub_path()
    cr.arc(x + radius, y + radius, radius, math.pi, 2 * math.pi)
    cr.arc(x + radius, y + length - radius, radius, 0, math.pi)
    cr.close_path()


class SlimScrollDrawingMixin:
    """Paints the track and the thumb."""

    def colours(self):
        context = self.area.get_style_context()
        found = {}
        for key, fallback in (("fg", (0.80, 0.84, 0.96)), ("accent", (0.54, 0.71, 0.98))):
            ok, rgba = context.lookup_color(f"loq_{key}")
            found[key] = (rgba.red, rgba.green, rgba.blue) if ok else fallback
        return found

    def on_draw(self, area, cr):
        geometry = self.geometry()
        shown = scroll_ease(self.opacity)
        if geometry is None or shown <= 0.01:
            return False
        top, length = geometry
        grow = scroll_ease(self.grow)
        colours = self.colours()
        width = SCROLL_REST + (SCROLL_HOVER - SCROLL_REST) * grow
        x = area.get_allocated_width() - SCROLL_INSET - width
        height = area.get_allocated_height()
        if grow > 0.01:  # a faint track under the pointer
            scroll_pill(cr, x, SCROLL_MARGIN, width, height - 2 * SCROLL_MARGIN)
            cr.set_source_rgba(*colours["fg"], 0.07 * grow * shown)
            cr.fill()
        colour = tuple(a + (b - a) * grow for a, b in zip(colours["fg"], colours["accent"]))
        scroll_pill(cr, x, top, width, length)
        cr.set_source_rgba(*colour, (0.34 + 0.56 * grow) * shown)
        cr.fill()
        return False


