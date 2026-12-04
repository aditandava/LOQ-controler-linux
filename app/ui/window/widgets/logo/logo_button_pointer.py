class LogoPointerMixin:
    def set_hover(self, on):
        self.hover = on
        self.area.queue_draw()
        return False

    def on_release(self, _area, event):
        if event.button == 1:
            self.open_page()
        return True
