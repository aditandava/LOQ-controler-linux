FAN_MIN_FPS = 12  # a busy computer is never drawn for less often than this: slower looks like a hang

FAN_MAX_HEIGHT = 130  # pixels: compact Dashboard; a taller fan would push the rest off it


def fan_height(width, shortest):
    """The height of a fan in a column `width` wide: square, within limits."""
    return max(shortest, min(FAN_MAX_HEIGHT, width))


