class ThemeWatchMixin:
    # ---- following HyDE
    def on_theme_change(self, callback):
        """Plugins call this to hear at once about a new theme or a changed settings file."""
        self.theme_listeners.append(callback)

    def notify_theme(self):
        for callback in list(self.theme_listeners):
            try:
                callback()
            except Exception:
                log(f"theme listener failed: {traceback.format_exc()}")

    def watch_theme(self):
        """Hears HyDE rewrite theme.css and reloads within a moment, not at the next 2 s tick."""
        try:
            from gi.repository import Gio
            THEME_FILE.parent.mkdir(parents=True, exist_ok=True)
            monitor = Gio.File.new_for_path(str(THEME_FILE.parent)).monitor_directory(
                Gio.FileMonitorFlags.WATCH_MOVES, None)  # also sees a file swapped in by rename
            monitor.connect("changed", self.on_theme_file)
            self.theme_monitor = monitor  # kept here, or it would stop
        except Exception as err:  # no file watching: the 2 s tick still follows HyDE
            log(f"theme watcher off: {err}")

    def on_theme_file(self, _monitor, file, other, _event):
        names = {file.get_basename(), other.get_basename() if other else None}
        if names.isdisjoint(THEME_WATCHED):
            return
        if self.theme_wait is not None:
            self.GLib.source_remove(self.theme_wait)
        # HyDE writes the file in pieces: act once it has been quiet for a moment.
        self.theme_wait = self.GLib.timeout_add(THEME_SETTLE_MS, self.theme_settled)

    def theme_settled(self):
        self.theme_wait = None
        self.load_theme()
        self.notify_theme()
        return False
