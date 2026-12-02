# -------------------------------------------------------------- slim scrollbar: pointer

class SlimScrollPointerMixin:
    """Hover, drag, track clicks and the mouse wheel."""

    def on_enter(self, _area, _event):
        self.hover = True
        self.wake()
        return False

    def on_leave(self, _area, _event):
        self.hover = False
        self.wake()  # lingers a moment, then fades
        return False

    def on_press(self, _area, event):
        if event.button != 1:
            return False
        geometry = self.geometry()
        if geometry is None:
            return False
        top, length = geometry
        if top <= event.y <= top + length:
            self.dragging, self.grab = True, event.y - top
            self.glide = None
        else:  # a click on the track: glide there, putting the thumb under the pointer
            self.glide_to(self.target_for(event.y - length / 2))
        self.wake()
        return True

    def on_release(self, _area, _event):
        self.dragging = False
        self.wake()
        return True

    def on_motion(self, _area, event):
        if self.dragging and self.geometry() is not None:
            self.adj.set_value(self.target_for(event.y - self.grab))
        return False

    def on_scroll(self, _area, event):
        """The mouse wheel over the strip scrolls the page like it does everywhere else."""
        direction = self.ui.Gdk.ScrollDirection
        if event.direction == direction.UP:
            amount = -1.0
        elif event.direction == direction.DOWN:
            amount = 1.0
        elif event.direction == direction.SMOOTH:
            amount = event.delta_y
        else:
            return False
        step = max(1.0, self.adj.get_page_size()) ** (2 / 3)  # the same distance GTK uses
        self.glide = None
        self.adj.set_value(self.adj.get_value() + amount * step)  # the adjustment clamps it
        return True

    def target_for(self, top):
        return value_for_thumb(top, self.area.get_allocated_height(), self.adj.get_lower(),
                               self.adj.get_upper(), self.adj.get_page_size())

    def glide_to(self, value):
        value = max(self.adj.get_lower(), min(value, self.adj.get_upper() - self.adj.get_page_size()))
        if self.animated():
            self.glide = (self.adj.get_value(), value, 0.0)
            self.run()
        else:
            self.adj.set_value(value)


