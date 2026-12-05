class RefreshMixin:
    """Periodic refresh. show_data() hands the new data to the show_* mixins."""

    # ---- refresh
    PANELS = ("show_stats", "show_live", "show_fans", "show_source", "show_profile", "show_charge", "show_idle",
              "show_lid", "show_health", "show_screen", "show_light", "show_keyboard", "show_locks", "show_toggles",
              "show_gpu", "show_auto")

    def spin(self):
        """Turns the Dashboard fans and meters. Always returns True: GLib removes a timer that
        returns anything else, and then every animation would stop for good."""
        guarded("animation timer", self.spin_once)
        return True

    def spin_once(self):
        now = time.monotonic()
        dt = min(now - self.spin_last, 0.25)
        self.spin_last = now
        if self.stack.get_visible_child_name() == "dashboard" and self.window.is_visible():
            # each picture on its own: one broken picture cannot stop the others
            for item in (*self.fan_wheels, *self.meter_arts, *getattr(self, "live_items", ())):
                area = getattr(item, "area", None)
                if area is not None and not getattr(area, "get_visible", lambda: True)():
                    continue
                name = f"animation {getattr(item, 'kind', 'fan')} #{id(item) % 10000}"
                guarded(name, item.step, dt, limit=5)

    def tick(self):
        """Runs every second. The Dashboard is read every second so it feels live; the other
        tabs only every second tick, which is plenty for them and kinder to the battery."""
        guarded("theme check", self.check_theme)
        self.ticks = getattr(self, "ticks", 0) + 1
        if self.on_dashboard() or self.ticks % 2 == 0:
            guarded("refresh", self.refresh)
        return True  # keeps the timer alive whatever happened

    def on_dashboard(self):
        try:
            return self.stack.get_visible_child_name() == "dashboard" and self.window.is_visible()
        except Exception:
            return False

    def check_theme(self):
        if self.load_theme():  # the file watcher is normally first; this is the safety net
            self.notify_theme()

    def refresh(self):
        if self.reading:
            self.refresh_queued = True
            return
        self.reading = True
        self.refresh_queued = False
        keys = tuple(getattr(self, "subwindows", {}).keys())
        detail_state = getattr(self, "detail_state", None)

        def done(data, error):
            self.reading = False
            if error:
                self.say(error, True)
            else:
                self.last_data = data
                self.show_data(data)
            if getattr(self, "refresh_queued", False):
                self.refresh_queued = False
                self.refresh()

        self.background(
            lambda: snapshot(self.meter, self.fan_watcher, self.gpu_temp,
                             detail_keys=keys, detail_state=detail_state,
                             gpu_monitor=getattr(self, "gpu_monitor", None)),
            done)

    def stat(self, key, number, unit="", level=None, charging=False, pill=None):
        """Sets one Dashboard card: the number (with a small unit), the picture and the pill.

        `level` is 0 to 1 for the picture, or None when the machine gives no reading."""
        value, art, pill_label = self.stats[key]
        live = getattr(self, "live_numbers", {}).get(key)
        if live is not None:  # counts up or down to the new number
            live.set(number, unit)
        else:
            text = self.GLib.markup_escape_text(number)
            if unit:
                text += f'<span size="small" alpha="65%"> {self.GLib.markup_escape_text(unit)}</span>'
            value.set_markup(text)
        art.set_reading(level, charging)
        if pill is not None:
            pill_label.set_text(pill)

    def show_data(self, data):
        for name in self.PANELS:  # each panel on its own: one failing panel cannot hide the rest
            guarded(name, getattr(self, name), data)
        if hasattr(self, "update_subwindows"):
            guarded("update_subwindows", self.update_subwindows, data)


