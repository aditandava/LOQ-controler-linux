def flow_rate_for(level):
    """Streams of air: turns per second."""
    return 0.0 if level <= 0 else 0.15 + 0.45 * level


def speed_color(level):
    """Red for a slow fan, blue for a fast one, purple on the way. Matte, not bright."""
    level = max(0.0, min(1.0, level))
    mix = level * level * (3 - 2 * level)  # stays longer near red and blue
    slow, fast = (0.89, 0.27, 0.24), (0.22, 0.53, 0.93)
    return tuple(a + (b - a) * mix for a, b in zip(slow, fast)) + (1.0,)
