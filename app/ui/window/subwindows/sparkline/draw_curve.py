class SparklineCurveMixin:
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
