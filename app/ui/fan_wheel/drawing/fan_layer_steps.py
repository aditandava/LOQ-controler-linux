FAN_LAYER_STEPS = 8  # the colour and blur are redrawn this many times between stop and top speed


def layer_level(level):
    """The level the baked layers are drawn for: rounded, so they are rarely redrawn."""
    return round(max(0.0, min(1.0, level)) * FAN_LAYER_STEPS) / FAN_LAYER_STEPS


def new_layer(width, height, scale):
    """An empty transparent picture the size of the fan area, and a context to draw on it.

    A plain image in memory, not a copy of the window's surface: turning it is then pure
    pixel work, with no round trip to the display server for every frame."""
    import cairo
    surface = cairo.ImageSurface(cairo.FORMAT_ARGB32, max(1, int(width * scale)), max(1, int(height * scale)))
    surface.set_device_scale(scale, scale)
    return surface, cairo.Context(surface)


def bake_housing(width, height, scale, mirror):
    """The casing, drawn once for a size. It never changes."""
    surface, ctx = new_layer(width, height, scale)
    fan_space(ctx, width, height, mirror)
    draw_housing(ctx)
    return surface


