# ---------------------------------------------------------------- memory wave circle
# A circle fills with two layers of slow waves, bubbles rise through the water and a dot
# orbits outside. Design box 160 x 135, centre (80, 72), water radius 36.

MEMORY_BUBBLES = ((66, 4.0, 0.0, 1.8), (90, 5.0, 1.5, 1.4), (78, 4.5, 2.8, 1.6), (98, 5.5, 0.8, 1.2))  # x, seconds, delay, size


def memory_surface(fill):
    """Height of the water for a memory fill between 0 and 1."""
    return 108 - 72 * meter_clamp(fill)


def memory_wave(x, level, shift):
    return level - 3 * math.sin(2 * math.pi * (x + shift) / 40)


def memory_line(level, shift):
    """The points of a wave across the water, left to right."""
    return [(x, memory_wave(x, level, shift)) for x in range(40, 121, 2)]


