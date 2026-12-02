def value_for_thumb(top, height, lower, upper, page):
    """The scroll position that puts the thumb's top edge at `top`. Inverse of thumb_geometry."""
    geometry = thumb_geometry(height, lower, lower, upper, page)
    if geometry is None:
        return lower
    length = geometry[1]
    room = height - 2 * SCROLL_MARGIN - length
    fraction = 0.0 if room <= 0 else (top - SCROLL_MARGIN) / room
    return lower + max(0.0, min(1.0, fraction)) * (upper - lower - page)


