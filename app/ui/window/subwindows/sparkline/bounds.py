class SparklineMathMixin:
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
