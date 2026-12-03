class LiveDashboardMixin:
    """What makes the Dashboard feel alive: a live graph on every card, numbers that count to
    their new value and card edges that turn amber or red when a reading gets high."""

    def build_live_card(self, box, key, body=None):
        """Makes a card's live graph and remembers the card for its edge colour. The graph goes
        under the picture unless `body` is given: then the caller places it."""
        spark = MiniSpark(self, key)
        self.live_items.append(spark)
        self.sparks[key] = spark
        self.dash_boxes[key] = box
        box.get_style_context().add_class("card-live")
        if body is None:
            self.add(box, spark.area)
        return spark

    def adapt_on_resize(self, body, overlay, spark):
        """A wide card puts the picture on the left and the graph on the right; a narrow one
        stacks them. The change waits for GTK to finish laying out, and has a gap between going
        sideways (400 px) and back (360 px) so a card on the edge cannot flicker."""
        Gtk = self.Gtk

        def apply():
            wide = body.get_allocated_width() >= (360 if body.get_orientation() == Gtk.Orientation.HORIZONTAL else 400)
            if wide == (body.get_orientation() == Gtk.Orientation.HORIZONTAL):
                return False
            body.set_orientation(Gtk.Orientation.HORIZONTAL if wide else Gtk.Orientation.VERTICAL)
            body.set_child_packing(overlay, not wide, not wide, 0, Gtk.PackType.START)
            body.set_child_packing(spark.area, wide, wide, 0, Gtk.PackType.START)
            spark.area.set_valign(Gtk.Align.CENTER if wide else Gtk.Align.FILL)
            spark.area.set_size_request(-1, 52 if wide else 28)
            return False

        body.connect("size-allocate", lambda *_: self.GLib.idle_add(apply))

    def live_number(self, key, label):
        number = LiveNumber(self, label)
        self.live_numbers[key] = number
        self.live_items.append(number)

    def show_live(self, data):
        """Feeds the live graphs and sets the edge colour of every card."""
        history = self.metric_history
        values = live_values(data)
        battery = data.get("battery") or {}
        charging = battery.get("status") == "Charging"
        for key, spark in self.sparks.items():
            spark.set_series(history.series(key), history.count(key))
            level = card_severity(key, values.get(key), charging)
            box = self.dash_boxes[key]
            self.flag(box, "card-warm", level == 1)
            self.flag(box, "card-hot", level == 2)
