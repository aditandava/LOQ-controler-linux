# ------------------------------------------------------------ battery power waveform
# Three layers of waves scroll across the card like an oscilloscope. They get taller and move
# faster the more power is drawn, and a glowing dot rides the front wave near the right edge.
# Design box 340 x 110, but the waves are stretched over the whole width of the card.

POWER_MIDDLE = 78.0  # design height of the middle of the waves
POWER_PERIOD = 100.0  # design width after which a wave repeats (so it can scroll for ever)
POWER_WAVE_SECONDS = (9.0, 13.0, 17.0)  # seconds for each layer to scroll one period
POWER_WAVE_HEIGHT = (16.0, 12.0, 10.0)  # tallest swing of each layer, front to back
POWER_WAVE_CYCLES = ((2, 3), (3, 5), (4, 7))  # whole cycles per period of the two sines in a layer
POWER_HEAD_AT = 0.88  # the glowing dot sits this far across the card


def power_wave(index, x):
    """A smooth wave between -1 and 1 that repeats every POWER_PERIOD."""
    turn = 2 * math.pi * x / POWER_PERIOD
    slow, fast = POWER_WAVE_CYCLES[index]
    return 0.6 * math.sin(slow * turn + index) + 0.4 * math.sin(fast * turn + 2 * index + 1)


def power_amplitude(level, active):
    """How tall the waves are: a flat, quiet line with no reading, taller as the draw grows."""
    return 0.55 + 1.1 * meter_clamp(level) if active else 0.2


