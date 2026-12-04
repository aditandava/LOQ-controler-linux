class RefreshShowMixin:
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
