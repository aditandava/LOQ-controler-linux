# -------------------------------------------------- Dashboard sub-windows: Cairo sparkline

class SparklineWidget:
    """Rolling line-and-area chart drawn in Cairo using the card's MeterArt colour."""

    def __init__(self, ui, color, fixed_range=None, unit=""):
        self.ui = ui
        self.color = color
        self.fixed_range = fixed_range
        self.unit = unit
        self.values = []
        self.area = ui.Gtk.DrawingArea()
        self.area.set_size_request(-1, 86)
        self.area.set_hexpand(True)
        self.area.connect("draw", self.on_draw)

    def set_series(self, values, color=None):
        self.values = list(values)
        if color is not None:
            self.color = color
        self.area.queue_draw()

    def on_draw(self, area, cr):
        guarded("sparkline draw", self.paint, area, cr)
        return False

    def paint(self, area, cr):
        w, h = area.get_allocated_width(), area.get_allocated_height()
        if w < 10 or h < 10:
            return
        ink = area.get_style_context().get_color(self.ui.Gtk.StateFlags.NORMAL)
        ir, ig, ib = ink.red, ink.green, ink.blue
        meter_rounded(cr, 0.5, 0.5, w - 1, h - 1, 10)
        cr.set_source_rgba(ir, ig, ib, 0.04)
        cr.fill_preserve()
        cr.set_source_rgba(ir, ig, ib, 0.10)
        cr.set_line_width(1)
        cr.stroke()
        if not self.values:
            return
        pad_x, pad_y = 10, 12
        lo, hi = self._bounds()
        span = max(1e-6, hi - lo)
        pts = self._points(w - 2 * pad_x, h - 2 * pad_y, pad_x, pad_y, lo, span)
        self._draw_guides(cr, w, pad_x, pad_y, h - 2 * pad_y, (ir, ig, ib))
        self._draw_curve(cr, pts, h - pad_y)
        self._draw_bounds_text(cr, w, pad_x, h, lo, hi, (ir, ig, ib))

    def _bounds(self):
        if self.fixed_range:
            lo, hi = self.fixed_range
            return min(lo, min(self.values)), max(hi, max(self.values))
        lo, hi = min(self.values), max(self.values)
        pad = max(1.0, (hi - lo) * 0.15)
        return max(0.0, lo - pad), hi + pad

    def _points(self, gw, gh, px, py, lo, span):
        n = len(self.values)
        if n == 1:
            y = py + gh * (1.0 - (self.values[0] - lo) / span)
            return [(px, y), (px + gw, y)]
        return [(px + gw * i / (n - 1), py + gh * (1.0 - (v - lo) / span))
                for i, v in enumerate(self.values)]

    def _draw_guides(self, cr, w, px, py, gh, ink):
        cr.set_source_rgba(*ink, 0.10)
        cr.set_line_width(1)
        cr.set_dash([3, 4])
        for frac in (0.25, 0.5, 0.75):
            y = round(py + gh * frac) + 0.5
            cr.move_to(px, y)
            cr.line_to(w - px, y)
            cr.stroke()
        cr.set_dash([])

    def _draw_curve(self, cr, pts, base_y):
        import cairo
        r, g, b = self.color
        cr.new_path()
        cr.move_to(pts[0][0], pts[0][1])
        for x, y in pts[1:]:
            cr.line_to(x, y)
        cr.line_to(pts[-1][0], base_y)
        cr.line_to(pts[0][0], base_y)
        cr.close_path()
        grad = cairo.LinearGradient(0, min(y for _, y in pts), 0, base_y)
        grad.add_color_stop_rgba(0, r, g, b, 0.32)
        grad.add_color_stop_rgba(1, r, g, b, 0.02)
        cr.set_source(grad)
        cr.fill()
        cr.new_path()
        cr.move_to(pts[0][0], pts[0][1])
        for x, y in pts[1:]:
            cr.line_to(x, y)
        cr.set_source_rgb(r, g, b)
        cr.set_line_width(2.2)
        cr.set_line_join(cairo.LINE_JOIN_ROUND)
        cr.set_line_cap(cairo.LINE_CAP_ROUND)
        cr.stroke()
        lx, ly = pts[-1]
        cr.set_source_rgba(r, g, b, 0.30)
        cr.arc(lx, ly, 5.5, 0, 2 * math.pi)
        cr.fill()
        cr.set_source_rgb(r, g, b)
        cr.arc(lx, ly, 3.0, 0, 2 * math.pi)
        cr.fill()

    def _draw_bounds_text(self, cr, w, px, h, lo, hi, ink):
        cr.set_source_rgba(*ink, 0.45)
        cr.set_font_size(10)
        cr.move_to(px + 2, 13)
        cr.show_text(f"{hi:.0f}{self.unit}")
        cr.move_to(px + 2, h - 5)
        cr.show_text(f"{lo:.0f}{self.unit}")
