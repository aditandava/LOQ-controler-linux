def power_points(index, width, scale, amplitude, flow):
    """The points of wave `index` across `width` pixels. `scale` turns design height into pixels."""
    shift = meter_phase(flow, POWER_WAVE_SECONDS[index]) * POWER_PERIOD
    points = []
    for step in range(0, int(width) + 4, 4):
        x = min(float(step), float(width))
        design = x * POWER_PERIOD / width
        height = amplitude * POWER_WAVE_HEIGHT[index] * power_wave(index, design + shift)
        points.append((x, (POWER_MIDDLE - height) * scale))
    return points


