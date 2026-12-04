class SparklineSetupMixin:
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
