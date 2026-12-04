class RefreshRunMixin:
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
