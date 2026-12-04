class SubWindowsUpdateMixin:
    def update_subwindow(self, key, data):
        view = self.subwindows.get(key)
        if not view:
            return
        _, updater_name = self.SUBWIN_BUILDERS[key]
        guarded(f"subwindow {key}", getattr(self, updater_name), view, data, self.metric_history)

    def update_subwindows(self, data):
        for key in list(self.subwindows):
            self.update_subwindow(key, data)
