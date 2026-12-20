class SettingsMixin:
    """Changing settings and sending them to the keyboard."""

    def _set_hyde_mode(self, mode):
        try:
            save_state(self.profiles, self.active_slot, hyde_mode=mode)
        except OSError as err:
            self.ui.say(f"Save failed: {err}", True)
            return
        # Light / Dark: HyDE takes over. Off: the active profile comes back as it was saved.
        self.current = _copy_profile(self.profiles[self.active_slot])
        self._refresh_ui()
        self._apply()

    def _set_watch_seconds(self, seconds):
        try:
            save_state(self.profiles, self.active_slot, watch_seconds=seconds)
        except OSError as err:
            self.ui.say(f"Save failed: {err}", True)
            return
        self.watch_row.update(WATCH_OPTS, seconds)

    def _set_effect(self, name):
        self.current["effect"] = name
        self._refresh_ui()
        self._apply()

    def _set_brightness(self, value):
        if load_hyde_auto():
            try:
                save_state(self.profiles, self.active_slot, hyde_brightness=value)
            except OSError as err:
                self.ui.say(f"Save failed: {err}", True)
                return
        else:
            self.current["brightness"] = value
        self._refresh_ui()
        self._apply()

    def _set_speed(self, value):
        self.current["speed"] = value
        self._refresh_ui()
        self._apply()

    def _apply(self):
        profile = hyde_profile() if load_hyde_auto() else _copy_profile(self.current)
        if not profile:
            self.ui.say("No wallpaper colours found — set a wallpaper first.", True)
            return
        self.ui.act(lambda: send_rgb(profile, self.ui.ActionError), "Applying RGB…")


