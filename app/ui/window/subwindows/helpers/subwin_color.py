def subwin_color(key, value=None):
    if key == "cpu_temp":
        return meter_ramp(METER_TEMP_STOPS, temp_level(value)) if value is not None else METER_TEMP_STOPS[0][1]
    if key == "cpu_use":
        return METER_LOAD
    if key == "memory":
        return METER_MEMORY_LIGHT
    if key == "igpu":
        return METER_IGPU_LIGHT
    if key == "dgpu":
        return METER_DGPU_LIGHT
    if key == "vram":
        return METER_VRAM_LIGHT
    if key == "battery":
        return battery_tint(0.8 if value is None else value / 100.0)
    return METER_POWER_LIGHT


def subwin_summary_text(summary, fmt="{:.0f}", unit=""):
    if not summary:
        return "Min —  ·  Avg —  ·  Max —"
    _, lo, avg, hi = summary
    return f"Min {fmt.format(lo)}{unit}  ·  Avg {fmt.format(avg)}{unit}  ·  Max {fmt.format(hi)}{unit}"
