# -------------------------------------------------------------------- meters: one frame

class MeterView:
    """What a picture needs to draw one frame."""

    def __init__(self):
        self.level = 0.0       # 0 to 1, drawn right now; eases towards the real reading
        self.clock = 0.0       # seconds of calm motion
        self.flow = 0.0        # like clock, but runs faster for bigger power draws
        self.ink = (0.9, 0.9, 0.9)  # text colour of the window, for the quiet lines
        self.active = False    # False: no reading
        self.charging = False


