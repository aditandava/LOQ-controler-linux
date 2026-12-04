class SubWindowsOpenMixin:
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
