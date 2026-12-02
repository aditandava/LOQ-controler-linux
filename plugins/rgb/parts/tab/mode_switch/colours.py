# ---------------------------------------------------------- Off / Light / Dark: colours

class ModeSwitchColoursMixin:
    """The HyDE colours of the pill, and following a new theme."""

    def reload_colours(self, force=False):
        """Reads the HyDE colours again and eases the pill into them.

        Cheap when theme.css has not been written since the last look; `force` skips that check.
        """
        stamp = file_stamp(THEME_FILE)
        if stamp == self.stamp and not force:
            return
        self.stamp = stamp
        fresh = hyde_shades()
        if fresh == self.shades:
            return
        if self.animated():
            # Start from what is on screen now, even halfway through an earlier fade.
            self.fade_from = self._palettes(self._theme(self.area))
            self.fade = 0.0
            self._run()
        self.shades = fresh
        self.area.queue_draw()

    def on_style(self, _area):
        self.reload_colours()    # a new HyDE theme, if theme.css has changed
        self.area.queue_draw()   # the window's own colours changed with it

    def _theme(self, area):
        context = area.get_style_context()
        theme = {}
        for key, fallback in (("bg", (0.12, 0.12, 0.18)), ("fg", (0.80, 0.84, 0.96)),
                              ("muted", (0.65, 0.68, 0.78)), ("accent", (0.54, 0.71, 0.98)),
                              ("accent2", (0.58, 0.89, 0.84))):
            found, rgba = context.lookup_color(f"loq_{key}")
            theme[key] = (rgba.red, rgba.green, rgba.blue) if found else fallback
        return theme

    def _build(self, shades, theme):
        """Pill colours for Off (grey), Light and Dark."""
        palettes = [[theme["muted"]] * 4]
        for tone in ("light", "dark"):
            if shades:
                palettes.append([tuple(v / 255 for v in hex_to_rgb(pick_tone(zone, tone)))
                                 for zone in shades])
            else:
                palettes.append([theme["accent"]] * 4)
        return palettes

    def _palettes(self, theme):
        """The pill colours right now: the current theme's, or a blend while they are fading in."""
        target = self._build(self.shades, theme)
        if self.fade >= 1.0 or self.fade_from is None:
            return target
        return mix_palettes(self.fade_from, target, ease_in_out(self.fade))


