class DashboardLayoutMixin:
    def apply_gpu_layout(self, mode):
        """Shows only the active GPU cards (iGPU / Hybrid / dGPU) in an uneven, compact grid."""
        if mode not in ("igpu", "hybrid", "dgpu"):
            mode = "igpu"
        if mode == getattr(self, "dash_gpu_mode", None):
            return
        self.dash_gpu_mode = mode
        grid = self.dash_grid
        for widget in self.dash_cards.values():
            if widget.get_parent() is grid:
                grid.remove(widget)
        # 12 columns, uneven on purpose: a tall hero, a tall slim battery, and rows that never
        # split into equal halves.
        top = [("cpu_temp", 0, 0, 4, 2), ("cpu_use", 4, 0, 5, 1), ("battery", 9, 0, 3, 2),
               ("memory", 4, 1, 5, 1)]
        layouts = {
            "igpu": top + [("igpu", 0, 2, 7, 1), ("watts", 7, 2, 5, 1), ("fans", 0, 3, 12, 1)],
            "hybrid": top + [("dgpu", 0, 2, 5, 1), ("igpu", 5, 2, 4, 1), ("vram", 9, 2, 3, 1),
                             ("watts", 0, 3, 5, 1), ("fans", 5, 3, 7, 1)],
            "dgpu": top + [("dgpu", 0, 2, 7, 1), ("vram", 7, 2, 5, 1), ("watts", 0, 3, 5, 1),
                           ("fans", 5, 3, 7, 1)],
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
