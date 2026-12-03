# ------------------------------------------------ live graph at the bottom of a Dashboard card

class MiniSpark:
    """A thin live graph: the line slides along as every new reading arrives, its end eases to
    the new value and a soft dot pulses on it. A small arrow says whether the reading is
    going up or down. Still (but correct) when GTK animations are switched off."""

    def __init__(self, ui, key):
        self.ui = ui
        self.key = key
        self.kind = f"spark {key}"
        self.area = ui.Gtk.DrawingArea()
        self.area.set_size_request(-1, 28)
        self.area.set_hexpand(True)
        self.area.connect("draw", self.on_draw)
        self.values = []
        self.count = 0          # readings pushed so far: tells a new reading from the same list
        self.before = None      # the newest reading before the latest one
        self.slide = 1.0        # 0 just after a new reading, 1 when the line has settled
        self.clock = 0.0
        self.waited = 0.0
        self.animate = True

    def set_series(self, values, count):
        """`values` are the latest readings, oldest first; `count` grows with every new one."""
        values = list(values)[-SPARK_SLOTS:]
        if count != self.count:
            self.before = self.values[-1] if self.values else None
            self.slide = 0.0 if self.before is not None else 1.0
            self.count = count
        self.values = values
        settings = self.ui.Gtk.Settings.get_default()
        self.animate = settings is None or bool(settings.get_property("gtk-enable-animations"))
        if not self.animate:
            self.slide = 1.0
            self.area.queue_draw()

    def step(self, dt):
        """Moves the graph on by dt seconds. Returns True while it is moving."""
        if not self.animate:
            return False
        self.clock += dt
        self.slide = min(1.0, self.slide + dt / SPARK_SLIDE)
        self.waited += dt
        if self.waited >= 1.0 / SPARK_FPS - 0.004:
            self.waited = 0.0
            self.area.queue_draw()
        return True

    def on_draw(self, area, cr):
        guarded(f"draw {self.kind}", self.paint, area, cr)  # a bug draws nothing; it never raises
        return False

    def trend(self):
        """(arrow, change) of the newest reading against ten readings ago, or None."""
        if len(self.values) < 4:
            return None
        change = self.values[-1] - self.values[max(0, len(self.values) - 11)]
        decimals = SPARK_DECIMALS.get(self.key, 0)
        if round(abs(change), decimals) == 0:
            return "▬", 0.0
        return ("▲" if change > 0 else "▼"), change

    def bounds(self, shown):
        low, high = min(shown), max(shown)
        span = max(SPARK_MIN_SPAN.get(self.key, SPARK_SPAN_DEFAULT), (high - low) * 1.2)
        middle = (low + high) / 2
        low = middle - span / 2
        if self.key != "cpu_temp" and low < 0:  # loads, memory and watts do not go below zero
            low = 0.0
        return low, low + span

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
        pad_top, pad_bottom = 12, 3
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
