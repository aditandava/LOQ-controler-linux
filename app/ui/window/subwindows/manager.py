# -------------------------------------------------- Dashboard sub-windows: manager

class SubWindowsMixin(SubCpuTempMixin, SubCpuLoadMixin, SubMemoryMixin, SubGpuMixin, SubBatteryMixin, SubPowerMixin):
    """Opens, closes, pins and updates clickable Dashboard detail sub-windows."""

    SUBWIN_BUILDERS = {
        "cpu_temp": ("build_sub_cpu_temp", "update_sub_cpu_temp"),
        "cpu_use": ("build_sub_cpu_load", "update_sub_cpu_load"),
        "memory": ("build_sub_memory", "update_sub_memory"),
        "igpu": ("build_sub_igpu", "update_sub_igpu"),
        "dgpu": ("build_sub_dgpu", "update_sub_dgpu"),
        "vram": ("build_sub_vram", "update_sub_vram"),
        "battery": ("build_sub_battery", "update_sub_battery"),
        "watts": ("build_sub_power", "update_sub_power"),
    }

    def subwin_hero_card(self, body, key, fixed_range, unit):
        card = self.card(body, SUBWINDOW_TITLES[key])
        top = self.Gtk.Box(spacing=8)
        value = self.label("…", "value")
        pill = self.label("…", "pill")
        pill.set_valign(self.Gtk.Align.CENTER)
        top.pack_start(value, True, True, 0)
        top.pack_end(pill, False, False, 0)
        self.add(card, top)
        summary = self.add(card, self.label("Min —  ·  Avg —  ·  Max —", "muted"))
        spark = SparklineWidget(self, subwin_color(key), fixed_range=fixed_range, unit=unit)
        self.add(card, spark.area)
        return {"value": value, "pill": pill, "summary": summary, "spark": spark}

    def subwin_grid(self, parent):
        grid = self.Gtk.Grid()
        grid.set_column_spacing(12)
        grid.set_row_spacing(6)
        self.add(parent, grid)
        return grid

    def open_subwindow(self, key):
        if key not in self.SUBWIN_BUILDERS:
            return
        existing = self.subwindows.get(key)
        if existing:
            existing["window"].present()
            return
        win = self.Gtk.Window(title=f"LOQ Center — {SUBWINDOW_TITLES[key]}")
        win.set_transient_for(self.window)
        win.set_position(self.Gtk.WindowPosition.CENTER_ON_PARENT)
        win.set_default_size(480, 580)
        win.get_style_context().add_class("loq")
        win.get_style_context().add_class("subwin")

        root = self.vbox(10)
        root.set_border_width(14)
        win.add(root)

        bar = self.Gtk.Box(spacing=8)
        bar.pack_start(self.label(SUBWINDOW_TITLES[key], "heading"), True, True, 0)
        pin_btn = self.Gtk.ToggleButton(label="Pin")
        pin_btn.set_tooltip_text("Keep this sub-window above other windows")
        pin_btn.connect("toggled", lambda btn: win.set_keep_above(btn.get_active()))
        close_btn = self.Gtk.Button(label="Close")
        close_btn.connect("clicked", lambda _b: win.close())
        bar.pack_end(close_btn, False, False, 0)
        bar.pack_end(pin_btn, False, False, 0)
        root.pack_start(bar, False, False, 0)

        scroller = self.Gtk.ScrolledWindow()
        body = self.vbox(10)
        scroller.add(body)
        slim = SlimScroll(self, scroller)
        root.pack_start(slim.overlay, True, True, 0)

        builder_name, _ = self.SUBWIN_BUILDERS[key]
        view = getattr(self, builder_name)(body)
        view["window"] = win
        self.subwindows[key] = view

        def on_key(_w, event):
            if event.keyval == self.Gdk.KEY_Escape:
                win.close()
                return True
            return False

        def on_delete(*_):
            self.subwindows.pop(key, None)
            return False

        win.connect("key-press-event", on_key)
        win.connect("delete-event", on_delete)
        win.show_all()
        if self.last_data is not None:
            self.update_subwindow(key, self.last_data)
        self.refresh()

    def update_subwindow(self, key, data):
        view = self.subwindows.get(key)
        if not view:
            return
        _, updater_name = self.SUBWIN_BUILDERS[key]
        guarded(f"subwindow {key}", getattr(self, updater_name), view, data, self.metric_history)

    def update_subwindows(self, data):
        for key in list(self.subwindows):
            self.update_subwindow(key, data)
