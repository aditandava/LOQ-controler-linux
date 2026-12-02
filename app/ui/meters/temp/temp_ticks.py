# ------------------------------------------------------------ CPU temperature gauge
# 40 ticks round a three-quarter circle light up from cool to hot as the CPU warms; a needle
# marks the level and embers float up in the middle. Design box 160 x 135, centre (80, 72).

TEMP_TICKS = 40
TEMP_START = 150.0  # degrees: the first tick is at the lower left...
TEMP_SWEEP = 240.0  # ...and they run clockwise over the top to the lower right
TEMP_EMBERS = ((68, 5.0, 0.0, 1.6), (78, 6.0, 1.2, 1.2), (88, 5.5, 2.4, 1.8),
               (96, 6.5, 3.4, 1.3), (73, 7.0, 4.4, 1.1), (84, 5.2, 0.6, 1.5))  # x, seconds, delay, size


