# -------------------------------------- slim scrollbar: maths (works without a display)

def scroll_ease(t):
    """Fast start, soft landing (0 to 1)."""
    return 1 - (1 - max(0.0, min(1.0, t))) ** 3


def scroll_approach(value, goal, amount):
    """Moves value towards goal by at most amount."""
    if value < goal:
        return min(goal, value + amount)
    return max(goal, value - amount)


def thumb_geometry(height, value, lower, upper, page):
    """(top, length) of the thumb in pixels, or None when the page fits and nothing scrolls."""
    span = upper - lower
    track = height - 2 * SCROLL_MARGIN
    if page <= 0 or span <= page + 0.5 or track <= SCROLL_MIN_THUMB:
        return None
    length = min(track, max(SCROLL_MIN_THUMB, track * page / span))
    fraction = (value - lower) / (span - page)
    return SCROLL_MARGIN + (track - length) * max(0.0, min(1.0, fraction)), length


def value_for_thumb(top, height, lower, upper, page):
    """The scroll position that puts the thumb's top edge at `top`. Inverse of thumb_geometry."""
    geometry = thumb_geometry(height, lower, lower, upper, page)
    if geometry is None:
        return lower
    length = geometry[1]
    room = height - 2 * SCROLL_MARGIN - length
    fraction = 0.0 if room <= 0 else (top - SCROLL_MARGIN) / room
    return lower + max(0.0, min(1.0, fraction)) * (upper - lower - page)


