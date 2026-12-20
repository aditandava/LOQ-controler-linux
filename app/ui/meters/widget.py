# ---------------------------------------------------------- animated picture widget

METER_DRAW = {"temp": draw_meter_temp, "load": draw_meter_load, "memory": draw_meter_memory,
              "battery": draw_meter_battery, "power": draw_meter_power}


class MeterArt:
    """A picture on a Dashboard card that shows one reading and moves while the tab is open.

    It follows the real reading smoothly and keeps a calm motion of its own going. It is
    still (but still correct) when GTK animations are switched off."""

    def __init__(self, ui, kind):
        self.ui = ui
        self.kind = kind
        self.area = ui.Gtk.DrawingArea()
        self.area.set_size_request(*METER_SIZE[kind])
        self.area.connect("draw", self.on_draw)
        self.view = MeterView()
        self.target = 0.0
        self.animate = True
        self.waited = 0.0  # seconds since the last redraw

    def set_reading(self, level, charging=False):
        """`level` is 0 to 1, or None when the machine gives no reading."""
        view = self.view
        changed = (level is not None) != view.active or bool(charging) != view.charging
        view.active = level is not None
        view.charging = bool(charging)
        self.target = 0.0 if level is None else meter_clamp(level)
        settings = self.ui.Gtk.Settings.get_default()
        self.animate = settings is None or bool(settings.get_property("gtk-enable-animations"))
        if changed or not self.animate:
            self.area.queue_draw()

    def step(self, dt):
        """Moves the picture on by dt seconds. Returns True while it is moving."""
        view = self.view
        if not self.animate:
            if view.level != self.target:
                view.level = self.target
                self.area.queue_draw()
            return False
        speed = 0.8 + 0.8 * view.level if self.kind == "power" else 1.0
        view.clock += dt
        view.flow += dt * speed
        view.level = meter_ease(view.level, self.target, dt)
        self.waited += dt
        if self.waited >= 1.0 / METER_FPS - 0.004:  # about 30 pictures a second is plenty
            self.waited = 0.0
            self.area.queue_draw()
        return True

    def on_draw(self, area, cr):
        guarded(f"draw {self.kind}", self.paint, area, cr)  # a bug draws nothing; it never raises
        return False

    def paint(self, area, cr):
        colour = area.get_style_context().get_color(self.ui.Gtk.StateFlags.NORMAL)
        self.view.ink = (colour.red, colour.green, colour.blue)
        METER_DRAW[self.kind](cr, area.get_allocated_width(), area.get_allocated_height(), self.view)


