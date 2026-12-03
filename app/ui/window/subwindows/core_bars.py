# -------------------------------------------------- Dashboard sub-windows: per-core bars

class CoreBarsWidget:
    """Compact grid of per-CPU usage bars drawn in Cairo."""

    def __init__(self, ui, color=METER_LOAD):
        self.ui = ui
        self.color = color
        self.cores = []
        self.area = ui.Gtk.DrawingArea()
        self.area.set_size_request(-1, 64)
        self.area.set_hexpand(True)
        self.area.connect("draw", self.on_draw)

    def set_cores(self, cores):
        self.cores = list(cores or ())
        cols = 4 if len(self.cores) >= 8 else max(1, min(4, len(self.cores)))
        rows = max(1, math.ceil(len(self.cores) / max(1, cols)))
        self.area.set_size_request(-1, max(36, rows * 28 + 8))
        self.area.queue_draw()

    def on_draw(self, area, cr):
        guarded("core bars draw", self.paint, area, cr)
        return False

    def paint(self, area, cr):
        w, h = area.get_allocated_width(), area.get_allocated_height()
        if w < 20 or not self.cores:
            return
        ink = area.get_style_context().get_color(self.ui.Gtk.StateFlags.NORMAL)
        ir, ig, ib = ink.red, ink.green, ink.blue
        n = len(self.cores)
        cols = 4 if n >= 8 else max(1, n)
        rows = math.ceil(n / cols)
        gap_x, gap_y = 10, 8
        cell_w = (w - gap_x * (cols - 1)) / cols
        cell_h = (h - gap_y * (rows - 1)) / rows
        bar_h = min(8.0, max(5.0, cell_h * 0.34))
        for idx, pct in enumerate(self.cores):
            col, row = idx % cols, idx // cols
            x = col * (cell_w + gap_x)
            y = row * (cell_h + gap_y)
            cr.set_source_rgba(ir, ig, ib, 0.72)
            cr.set_font_size(10.5)
            cr.move_to(x, y + 10)
            cr.show_text(f"C{idx}")
            val_text = "…" if pct is None else f"{pct:.0f}%"
            ext = cr.text_extents(val_text)
            cr.set_source_rgba(ir, ig, ib, 0.85)
            cr.move_to(x + cell_w - ext.width, y + 10)
            cr.show_text(val_text)
            by = y + 14
            meter_rounded(cr, x, by, cell_w, bar_h, bar_h / 2)
            cr.set_source_rgba(ir, ig, ib, 0.14)
            cr.fill()
            frac = 0.0 if pct is None else meter_clamp(pct / 100.0)
            fill_w = max(bar_h if frac > 0.01 else 0.0, cell_w * frac)
            if fill_w > 0:
                meter_rounded(cr, x, by, min(cell_w, fill_w), bar_h, bar_h / 2)
                cr.set_source_rgb(*self.color)
                cr.fill()
