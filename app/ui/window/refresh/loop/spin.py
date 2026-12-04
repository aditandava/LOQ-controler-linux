class RefreshSpinMixin:
    # ---- refresh
    PANELS = ("show_stats", "show_live", "show_fans", "show_source", "show_profile", "show_charge", "show_idle",
              "show_health", "show_screen", "show_light", "show_keyboard", "show_toggles",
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
