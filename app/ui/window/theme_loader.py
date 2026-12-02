class ThemeMixin:
    """Loading the CSS and the per-tab wallpaper, and following HyDE as it changes them."""

    # ---- window
    def load_theme(self):
        """Reloads the style when the colours, the background choice or the wallpaper change.

        True when a new style was applied, so the caller can tell the plugins.
        """
        try:
            colors_stamp = THEME_FILE.stat().st_mtime_ns
        except OSError:
            colors_stamp = 0
        source = background_source(load_look())
        try:
            picture_stamp = source[1].stat().st_mtime_ns if source[1] else 0
        except OSError:
            picture_stamp = 0
        stamp = (colors_stamp, source, picture_stamp)
        if stamp == self.theme_stamp:
            return False
        theme = read(THEME_FILE)
        scenes = prepare_scenes() if source[0] == "scenes" else {}
        picture = None if scenes else prepare_background(source, theme_colors(theme))
        if scenes:
            attempts = [(None, scenes), (None, None)]
        else:
            attempts = [(picture, None), (None, None)] if picture else [(None, None)]
        for use, tabs in attempts:  # plain colours if the pictures fail
            try:
                self.provider.load_from_data(build_css(theme, use, tabs).encode())
                self.theme_stamp = stamp
                self.scenes_on = bool(tabs)
                self.apply_scene()
                return True
            except self.GLib.Error as err:
                log(f"theme not applied: {err}")
                print(f"Theme not applied: {err}", file=sys.stderr)
        return False

    def apply_scene(self):
        """Gives the window the wallpaper of the tab that is showing."""
        window = getattr(self, "window", None)
        if window is None:
            return
        context = window.get_style_context()
        for name in set(TAB_SCENES.values()) | {DEFAULT_SCENE}:
            context.remove_class(f"scene-{name}")
        if getattr(self, "scenes_on", False):
            context.add_class(scene_class(self.stack.get_visible_child_name()))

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


