class FanWheelInitMixin:
    def __init__(self, ui, size=84, mirror=False):
        self.ui = ui
        self.mirror = mirror
        self.area = ui.Gtk.DrawingArea()
        self.shortest = size  # the smallest width and height
        self.height = size
        self.area.set_size_request(size, size)
        self.area.connect("size-allocate", self.on_resize)
        self.area.connect("draw", self.on_draw)
        self.angle = 0.0   # blades
        self.streak = 0.0  # motion blur
        self.flow = 0.0    # airflow streaks, 0 to 1 round and round
        self.waited = 0.0  # seconds towards the next picture; keeps the rhythm even
        self.since = 0.0   # seconds since the last picture: how far the blades turn
        self.level = 0.0   # 0 to 1, drawn right now; eases towards the target
        self.target = 0.0
        self.rpm = None    # None: no reading
        self.housing, self.housing_key = None, None  # baked casing
        self.rotor, self.rotor_key = None, None      # baked turning layers and top layer
        self.rotor_level = 0.0   # the speed level the baked layers were drawn for
        self.rebuild = None      # layers for a new speed level, being drawn between pictures
        self.rebuild_for = None
        self.rebuild_layers = []
        self.baked_for = 0.0     # seconds the current picture spent drawing layers it had to
        self.cost = 0.0  # seconds one picture takes to draw, smoothed: a slow computer gets fewer pictures

    def on_resize(self, area, allocation):
        """The window gives the width; the height follows it. Only the height is requested,
        so the window can always be made narrow again."""
        height = fan_height(allocation.width, self.shortest)
        if height != self.height:
            self.height = height
            self.ui.GLib.idle_add(self.apply_height)  # not while the window is being laid out

    def apply_height(self):
        self.area.set_size_request(self.shortest, self.height)
        return False  # once
