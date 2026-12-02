def mix_rgb(a, b, t):
    return tuple(x + (y - x) * t for x, y in zip(a, b))


def mix_palettes(a, b, t):
    """Blends two sets of pill palettes (a list of rgb colours for each mode): t=0 is a, t=1 is b."""
    return [[mix_rgb(x, y, t) for x, y in zip(pa, pb)] for pa, pb in zip(a, b)]


def blend_palette(palettes, position):
    """The pill colours when it sits at `position` (0 = first segment, 1 = second, ...)."""
    position = max(0.0, min(len(palettes) - 1.0, position))
    first = min(int(position), len(palettes) - 2)
    return [mix_rgb(a, b, position - first) for a, b in zip(palettes[first], palettes[first + 1])]
