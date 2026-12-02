# -------------------------------------------------------- Off / Light / Dark: animation

class ModeSwitchAnimationMixin:
    """The sliding pill and the colour fade."""

    def animated(self):
        settings = self.ui.Gtk.Settings.get_default()
        return settings is None or bool(settings.get_property("gtk-enable-animations"))

    def _run(self):
        """One timer drives the slide and the colour fade."""
        if self.timer is None:
            self.last = self.ui.GLib.get_monotonic_time()
            self.timer = self.ui.GLib.timeout_add(16, self._tick)

    def set_mode(self, mode):
        index = self._index_of(mode)
        if index == self.index:
            return
        self.index = index
        if not self.animated():
            self.edges, self.progress = (index, index + 1), 1.0
            self.area.queue_draw()
            return
        self.start, self.progress = self.edges, 0.0  # also fine halfway through a slide
        self._run()

    def step(self, dt):
        """Moves the pill and the colours on by dt seconds. True while something still moves."""
        if self.progress < 1.0:
            self.progress = min(1.0, self.progress + dt / MODE_SLIDE_SECONDS)
            self.edges = pill_edges(self.start, (self.index, self.index + 1), self.progress)
        if self.fade < 1.0:
            self.fade = min(1.0, self.fade + dt / MODE_FADE_SECONDS)
        self.area.queue_draw()
        return self.progress < 1.0 or self.fade < 1.0

    def _tick(self):
        now = self.ui.GLib.get_monotonic_time()  # microseconds
        moving = self.step(min(0.05, (now - self.last) / 1e6))  # no jumps after a stall
        self.last = now
        if not moving:
            self.timer = None
        return moving


