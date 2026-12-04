class RefreshThemeMixin:
    def _follow_theme(self):
        """The switch takes on a new HyDE theme (or a mode changed elsewhere) with no reload."""
        self._seen = (file_stamp(THEME_FILE), file_stamp(RGB_JSON))
        follow = getattr(self.ui, "on_theme_change", None)
        if follow:
            follow(self._theme_changed)  # LOQ Center calls us the moment HyDE writes theme.css
        else:  # an older LOQ Center cannot tell us, so look once a second
            self.ui.GLib.timeout_add(1000, self._theme_poll)

    def _theme_poll(self):
        seen = (file_stamp(THEME_FILE), file_stamp(RGB_JSON))
        if seen != self._seen:
            self._seen = seen
            self._theme_changed()
        return True

    def _theme_changed(self):
        if load_hyde_mode() != self.mode_switch.mode:
            self._refresh_ui()  # the mode was changed elsewhere: the rows and the note follow
        self.mode_switch.reload_colours(force=True)
