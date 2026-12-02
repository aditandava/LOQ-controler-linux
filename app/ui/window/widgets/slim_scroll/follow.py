# --------------------------------------------------- slim scrollbar: following the page

class SlimScrollFollowMixin:
    """Shows the strip only while there is something to scroll, and wakes it when the page moves."""

    def on_value(self, _adj):
        self.wake()

    def needs_bar(self):
        """True while the page is taller than the window. Asks the adjustment, not the strip,
        because a hidden strip has no size to ask."""
        page = self.adj.get_page_size()
        return page > 0 and self.adj.get_upper() - self.adj.get_lower() > page + 0.5

    def on_range(self, _adj):
        self.area.queue_draw()
        if not self.range_pending:
            self.range_pending = True
            self.ui.GLib.idle_add(self.sync_strip)  # not while the window is being laid out

    def sync_strip(self):
        self.range_pending = False
        show = self.needs_bar()
        if self.area.get_visible() != show:
            self.area.set_visible(show)
        return False


