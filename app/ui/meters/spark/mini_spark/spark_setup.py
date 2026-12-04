class MiniSparkSetupMixin:
    def __init__(self, ui, key):
        self.ui = ui
        self.key = key
        self.kind = f"spark {key}"
        self.area = ui.Gtk.DrawingArea()
        self.area.set_size_request(-1, 30)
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
