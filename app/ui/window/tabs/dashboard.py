class DashboardMixin:
    """Dashboard tab (stats, fans, presets)."""

    METER_KINDS = {"cpu_temp": "temp", "cpu_use": "load", "memory": "memory",
                   "igpu": "igpu", "dgpu": "dgpu", "vram": "vram",
                   "battery": "battery", "watts": "power"}  # card -> animated picture

    def build_dashboard(self):
        page = self.page("dashboard", "Dashboard")
        grid = self.Gtk.Grid()
        grid.set_column_homogeneous(True)
        grid.set_column_spacing(6)
        grid.set_row_spacing(6)
        page.pack_start(grid, False, False, 0)
        self.dash_grid = grid
        self.dash_gpu_mode = None
        self.dash_cards = {}
        self.stats = {}
        for key, title in (
            ("cpu_temp", "CPU temperature"), ("cpu_use", "CPU load"), ("memory", "Memory"),
            ("igpu", "iGPU load"), ("dgpu", "dGPU load"), ("vram", "VRAM"),
            ("battery", "Battery"), ("watts", "Battery power"), ("fans", "Fans"),
        ):
            box = self.vbox(3)
            box.get_style_context().add_class("card")
            box.get_style_context().add_class(f"k-{key}")  # its own colour and shape
            if key == "fans":
                self.add(box, self.label(title, "muted"))
                self.build_fan_card(box)
                self.dash_cards[key] = box
            else:
                self.build_meter_card(box, key, title)
                self.dash_cards[key] = self.clickable_card(key, box)
        self.apply_gpu_layout(gpu_inventory()["mode"])
        card = self.card(page, "One-click presets")
        row = self.Gtk.Box(spacing=8)
        row.set_homogeneous(True)
        self.preset_buttons = {}
        for key, preset in PRESETS.items():
            button = self.button(preset[0], lambda k=key: self.act(lambda: apply_preset(k)))
            row.pack_start(button, True, True, 0)
            self.preset_buttons[key] = button
        self.add(card, row)

    def apply_gpu_layout(self, mode):
        """Shows only the active GPU cards (iGPU / Hybrid / dGPU) and keeps rows balanced."""
        if mode not in ("igpu", "hybrid", "dgpu"):
            mode = "igpu"
        if mode == getattr(self, "dash_gpu_mode", None):
            return
        self.dash_gpu_mode = mode
        grid = self.dash_grid
        for widget in self.dash_cards.values():
            if widget.get_parent() is grid:
                grid.remove(widget)
        top = [("cpu_temp", 0, 0, 3, 2), ("cpu_use", 3, 0, 3, 1), ("memory", 3, 1, 3, 1)]
        layouts = {  # different sizes on purpose: one big card, tall and wide ones, small ones
            "igpu": top + [("igpu", 0, 2, 4, 1), ("battery", 4, 2, 2, 2), ("watts", 0, 3, 4, 1),
                           ("fans", 0, 4, 6, 1)],
            "hybrid": top + [("dgpu", 0, 2, 4, 1), ("battery", 4, 2, 2, 2), ("igpu", 0, 3, 2, 1),
                             ("vram", 2, 3, 2, 1), ("watts", 0, 4, 6, 1), ("fans", 0, 5, 6, 1)],
            "dgpu": top + [("dgpu", 0, 2, 4, 1), ("battery", 4, 2, 2, 2), ("vram", 0, 3, 4, 1),
                           ("watts", 0, 4, 6, 1), ("fans", 0, 5, 6, 1)],
        }
        shown = {k for k, *_ in layouts[mode]}
        for key, widget in self.dash_cards.items():
            self.visible(widget, key in shown)
        for key, col, row, width, height in layouts[mode]:
            grid.attach(self.dash_cards[key], col, row, width, height)

    def clickable_card(self, key, box):
        """Wraps a dashboard meter card so clicking anywhere on it opens its sub-window."""
        box.get_style_context().add_class("card-clickable")
        event_box = self.Gtk.EventBox()
        event_box.set_visible_window(False)
        event_box.set_above_child(True)
        mask = self.Gdk.EventMask
        event_box.add_events(mask.BUTTON_PRESS_MASK | mask.ENTER_NOTIFY_MASK | mask.LEAVE_NOTIFY_MASK)
        event_box.add(box)

        def on_realize(widget):
            win = widget.get_window()
            if win:
                win.set_cursor(self.Gdk.Cursor.new_from_name(widget.get_display(), "pointer"))

        def on_press(_w, event):
            if event.type == self.Gdk.EventType.BUTTON_PRESS and event.button == 1:
                self.open_subwindow(key)
                return True
            return False

        event_box.connect("realize", on_realize)
        event_box.connect("enter-notify-event", lambda *_: self.flag(box, "card-hover", True) or False)
        event_box.connect("leave-notify-event", lambda *_: self.flag(box, "card-hover", False) or False)
        event_box.connect("button-press-event", on_press)
        return event_box

    def build_meter_card(self, box, key, title):
        """A card with its title and status pill on top, the animated picture and the number."""
        Align = self.Gtk.Align
        head = self.Gtk.Box(spacing=8)
        head.pack_start(self.label(title, "muted"), True, True, 0)
        pill = self.label("…", "pill")
        pill.set_line_wrap(False)
        pill.set_valign(Align.CENTER)
        head.pack_end(pill, False, False, 0)
        self.add(box, head)
        art = MeterArt(self, self.METER_KINDS[key])
        self.meter_arts.append(art)
        value = self.label("…", "value")
        value.set_line_wrap(False)
        if key in ("cpu_temp", "cpu_use", "memory", "igpu", "dgpu", "vram"):
            value.get_style_context().add_class("gauge")
        if key == "cpu_temp":
            value.get_style_context().add_class("hero")  # the big card gets a bigger number
        self.live_number(key, value)
        if key == "watts":  # the big number sits above the waves, which fill the card's width
            self.add(box, value)
            art.area.set_hexpand(True)
            self.add(box, art.area)
            self.build_live_card(box, key)
        else:  # the number sits in the picture; a wide card puts the graph beside the picture
            overlay = self.Gtk.Overlay()
            overlay.add(art.area)
            value.set_halign(Align.CENTER)
            value.set_valign(Align.START if key == "battery" else Align.CENTER)
            value.set_margin_top(4)
            overlay.add_overlay(value)
            overlay.set_overlay_pass_through(value, True)
            body = self.Gtk.Box(orientation=self.Gtk.Orientation.VERTICAL, spacing=6)
            body.pack_start(overlay, True, True, 0)
            spark = self.build_live_card(box, key, body)
            body.pack_start(spark.area, False, False, 0)
            box.pack_start(body, True, True, 0)
            if key not in ("cpu_temp", "battery"):  # the tall cards stay upright
                self.adapt_on_resize(body, overlay, spark)
        self.stats[key] = (value, art, pill)
