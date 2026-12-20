# ------------------------------------------------------------ Dashboard meters: shared parts
# Five animated pictures on the Dashboard cards (CPU temp, CPU load, memory, battery, battery
# power). This part holds their colours, sizes and the small drawing helpers they share.
# Colours are (red, green, blue) from 0 to 1. Each picture is drawn in a design box and scaled
# to fit its card, so the same drawing works at any size.

METER_ROUND = 1  # cairo.LINE_CAP_ROUND and cairo.LINE_JOIN_ROUND are both 1
METER_FPS = 30   # about 30 pictures a second is plenty for slow, calm motion


def meter_hex(text):
    return tuple(int(text[i:i + 2], 16) / 255 for i in (1, 3, 5))


METER_NO_READING = meter_hex("#6b7686")  # grey: the machine gives no reading
METER_TEMP_STOPS = ((0.0, meter_hex("#34d399")), (0.45, meter_hex("#a3d65c")),
                    (0.70, meter_hex("#f5a524")), (1.0, meter_hex("#ef4444")))
METER_LOAD, METER_LOAD_LIGHT = meter_hex("#8b7cf6"), meter_hex("#c4bcff")
METER_MEMORY, METER_MEMORY_DEEP = meter_hex("#1f9e78"), meter_hex("#146b53")
METER_MEMORY_LIGHT, METER_MEMORY_SURFACE = meter_hex("#5eead4"), meter_hex("#6ee7b7")
METER_POWER, METER_POWER_LIGHT, METER_POWER_DARK = (
    meter_hex("#d99a2b"), meter_hex("#ffc762"), meter_hex("#8a5a1a"))
METER_BATTERY_GREEN, METER_BATTERY_AMBER, METER_BATTERY_RED = (
    meter_hex("#6aa832"), meter_hex("#f5a524"), meter_hex("#ef4444"))

METER_BOX = {"temp": (160, 135), "load": (160, 135), "memory": (160, 135),
             "battery": (160, 135), "power": (340, 110)}  # design box of each picture
METER_SIZE = {"temp": (150, 126), "load": (150, 126), "memory": (150, 126),
              "battery": (150, 126), "power": (200, 110)}  # smallest size on screen

METER_TEMP_COOL, METER_TEMP_HOT = 25.0, 90.0  # degrees C drawn at the bottom and top of the gauge
METER_POWER_FULL = 80.0                       # watts drawn as the tallest, fastest waves


def meter_clamp(value, low=0.0, high=1.0):
    return max(low, min(high, value))


def meter_mix(a, b, amount):
    return tuple(x + (y - x) * amount for x, y in zip(a, b))


def meter_ramp(stops, level):
    """The colour at `level` along (position, colour) stops."""
    level = meter_clamp(level)
    for (p0, c0), (p1, c1) in zip(stops, stops[1:]):
        if level <= p1:
            return meter_mix(c0, c1, (level - p0) / (p1 - p0))
    return stops[-1][1]


def meter_phase(clock, seconds, delay=0.0):
    """Where a loop of `seconds` is at `clock`, from 0 up to 1, starting after `delay`."""
    return ((clock - delay) / seconds) % 1.0


def meter_rise(phase):
    """Fades in over the first part of a loop and out over the last: for things that drift up."""
    return meter_clamp(min(phase / 0.15, (1.0 - phase) / 0.3))


def meter_bump(phase):
    """A smooth 0 - 1 - 0 swell over one loop."""
    return 0.5 - 0.5 * math.cos(2 * math.pi * phase)


def meter_ease(level, target, dt):
    """Moves `level` towards `target`: quick at first, then gently."""
    level += (target - level) * min(1.0, dt * 2.5)
    return target if abs(level - target) < 0.002 else level


def battery_tint(level):
    """Green while the battery is well charged, amber and then red as it runs low."""
    if level < 0.2:
        return METER_BATTERY_RED
    if level < 0.4:
        return meter_mix(METER_BATTERY_RED, METER_BATTERY_AMBER, (level - 0.2) / 0.2)
    return meter_mix(METER_BATTERY_AMBER, METER_BATTERY_GREEN, meter_clamp((level - 0.4) / 0.2))


class MeterView:
    """What a picture needs to draw one frame."""

    def __init__(self):
        self.level = 0.0       # 0 to 1, drawn right now; eases towards the real reading
        self.clock = 0.0       # seconds of calm motion
        self.flow = 0.0        # like clock, but runs faster for bigger power draws
        self.ink = (0.9, 0.9, 0.9)  # text colour of the window, for the quiet lines
        self.active = False    # False: no reading
        self.charging = False


# ---- drawing helpers

def meter_space(cr, width, height, box):
    """Moves and scales `cr` so that the design box fills the middle of the area."""
    scale = min(width / box[0], height / box[1])
    cr.translate((width - box[0] * scale) / 2, (height - box[1] * scale) / 2)
    cr.scale(scale, scale)


def meter_circle(cr, x, y, radius):
    cr.new_path()
    cr.arc(x, y, radius, 0, 2 * math.pi)


def meter_ring(cr, x, y, radius, color, width, dash=None):
    cr.save()
    meter_circle(cr, x, y, radius)
    cr.set_line_width(width)
    if dash:
        cr.set_dash(list(dash))
        cr.set_line_cap(METER_ROUND)  # a short dash with round ends is a dot
    cr.set_source_rgba(*color)
    cr.stroke()
    cr.restore()


def meter_dot(cr, x, y, radius, color):
    meter_circle(cr, x, y, radius)
    cr.set_source_rgba(*color)
    cr.fill()


def meter_line(cr, x1, y1, x2, y2, color, width, dash=None):
    cr.save()
    cr.new_path()
    cr.move_to(x1, y1)
    cr.line_to(x2, y2)
    cr.set_line_width(width)
    cr.set_line_cap(METER_ROUND)
    if dash:
        cr.set_dash(list(dash))
    cr.set_source_rgba(*color)
    cr.stroke()
    cr.restore()


def meter_polyline(cr, points):
    """Adds the points to the current path as one line (call new_path first)."""
    for index, (x, y) in enumerate(points):
        (cr.line_to if index else cr.move_to)(x, y)


def meter_rounded(cr, x, y, width, height, radius):
    """Adds a rounded rectangle as a fresh path."""
    cr.new_path()
    cr.arc(x + width - radius, y + radius, radius, -math.pi / 2, 0)
    cr.arc(x + width - radius, y + height - radius, radius, 0, math.pi / 2)
    cr.arc(x + radius, y + height - radius, radius, math.pi / 2, math.pi)
    cr.arc(x + radius, y + radius, radius, math.pi, 3 * math.pi / 2)
    cr.close_path()


# ---- what the readings mean in words and in picture levels

def temp_level(celsius):
    return meter_clamp((celsius - METER_TEMP_COOL) / (METER_TEMP_HOT - METER_TEMP_COOL))


def temp_word(celsius):
    if celsius is None:
        return "No reading"
    return "Cool" if celsius < 50 else "Warm" if celsius < 70 else "Hot" if celsius < 85 else "Very hot"


def load_word(percent):
    if percent is None:
        return "Measuring"
    return "Idle" if percent < 15 else "Steady" if percent < 60 else "Busy"


def power_level(watts):
    return meter_clamp(watts / METER_POWER_FULL)


def hours_text(hours):
    """3.12 hours as '3h 07m'. None when there is no sensible estimate."""
    if hours is None or hours < 0 or hours > 48:
        return None
    minutes = int(round(hours * 60))
    return f"{minutes // 60}h {minutes % 60:02d}m"
