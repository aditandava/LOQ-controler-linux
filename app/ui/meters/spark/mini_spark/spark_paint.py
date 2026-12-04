class MiniSparkPaintMixin:
    def paint(self, area, cr):
        import cairo
        w, h = area.get_allocated_width(), area.get_allocated_height()
        if w < 20 or h < 14 or not self.values:
            return
        ink = area.get_style_context().get_color(self.ui.Gtk.StateFlags.NORMAL)
        ink = (ink.red, ink.green, ink.blue)
        eased = 1.0 - (1.0 - self.slide) ** 3
        shown = list(self.values)
        if self.before is not None and len(shown) > 1:  # the end of the line eases to the new value
            shown[-1] = self.before + (shown[-1] - self.before) * eased
        colour = spark_colour(self.key, shown[-1])
        low, high = self.bounds(shown)
        pad_top, pad_bottom = 14, 4
        gh = h - pad_top - pad_bottom
        step_x = w / (SPARK_SLOTS - 1)
        shift = step_x * (1.0 - eased) if len(shown) > 1 else 0.0  # slides left as it settles
        last = len(shown) - 1
        points = [(w - (last - i) * step_x + shift,
                   pad_top + gh * (1.0 - (v - low) / (high - low))) for i, v in enumerate(shown)]
        cr.save()
        cr.rectangle(0, 0, w, h)
        cr.clip()
        cr.set_source_rgba(*ink, 0.10)  # quiet baseline
        cr.set_line_width(1)
        cr.set_dash([2, 4])
        cr.move_to(0, h - 2.5)
        cr.line_to(w, h - 2.5)
        cr.stroke()
        cr.set_dash([])
        if len(points) > 1:
            cr.new_path()
            cr.move_to(points[0][0], h)
            for x, y in points:
                cr.line_to(x, y)
            cr.line_to(points[-1][0], h)
            cr.close_path()
            fade = cairo.LinearGradient(0, pad_top, 0, h)
            fade.add_color_stop_rgba(0, *colour, 0.30)
            fade.add_color_stop_rgba(1, *colour, 0.0)
            cr.set_source(fade)
            cr.fill()
            cr.new_path()
            for index, (x, y) in enumerate(points):
                (cr.move_to if index == 0 else cr.line_to)(x, y)
            cr.set_source_rgb(*colour)
            cr.set_line_width(1.8)
            cr.set_line_join(METER_ROUND)
            cr.set_line_cap(METER_ROUND)
            cr.stroke()
        x, y = points[-1]
        x = min(x, w - 5)  # the dot stays inside the card while the line slides in
        pulse = 0.5 + 0.5 * math.sin(self.clock * 3.2) if self.animate else 0.0
        cr.set_source_rgba(*colour, 0.18 + 0.20 * pulse)
        cr.arc(x, y, 4.5 + 2.0 * pulse, 0, 2 * math.pi)
        cr.fill()
        cr.set_source_rgb(*colour)
        cr.arc(x, y, 2.4, 0, 2 * math.pi)
        cr.fill()
        cr.restore()
        trend = self.trend()
        if trend:
            arrow, change = trend
            decimals = SPARK_DECIMALS.get(self.key, 0)
            text = arrow if arrow == "▬" else f"{arrow} {abs(change):.{decimals}f}{SPARK_UNITS[self.key]}"
            cr.set_font_size(10)
            cr.set_source_rgba(*ink, 0.55)
            cr.move_to(2, 10)
            cr.show_text(text)
