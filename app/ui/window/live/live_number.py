# ---------------------------------------------- a Dashboard number that counts to its new value

class LiveNumber:
    """Shows a card's big number and eases it to each new reading instead of jumping.

    Words such as "Sleep" or "n/a" are shown straight away. With GTK animations switched off
    every number is shown straight away too."""

    kind = "number"
    area = None  # nothing to hide or redraw: the label is the widget

    def __init__(self, ui, label):
        self.ui = ui
        self.label = label
        self.target = None
        self.shown = None
        self.decimals = 0
        self.unit = ""
        self.text = None

    def set(self, number, unit=""):
        self.unit = unit
        try:
            target = float(number)
        except (TypeError, ValueError):
            self.target = self.shown = None
            self.render(str(number))
            return
        self.decimals = len(number.split(".")[1]) if "." in number else 0
        settings = self.ui.Gtk.Settings.get_default()
        animate = settings is None or bool(settings.get_property("gtk-enable-animations"))
        self.target = target
        if self.shown is None or not animate:
            self.shown = target
            self.render()

    def step(self, dt):
        """Moves the number on by dt seconds. Returns True while it is still counting."""
        if self.shown is None or self.shown == self.target:
            return False
        self.shown += (self.target - self.shown) * (1.0 - math.exp(-9.0 * dt))
        if abs(self.target - self.shown) < 0.5 * 10 ** -self.decimals:
            self.shown = self.target
        self.render()
        return self.shown != self.target

    def render(self, words=None):
        number = words if words is not None else f"{self.shown:.{self.decimals}f}"
        text = number + "\0" + self.unit
        if text == self.text:  # nothing changed: do not make GTK lay the label out again
            return
        self.text = text
        markup = self.ui.GLib.markup_escape_text(number)
        if self.unit:
            markup += f'<span size="small" alpha="65%"> {self.ui.GLib.markup_escape_text(self.unit)}</span>'
        self.label.set_markup(markup)
