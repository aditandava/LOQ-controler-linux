# --------------------------- meters: what the readings mean in words and picture levels

def temp_level(celsius):
    return meter_clamp((celsius - METER_TEMP_COOL) / (METER_TEMP_HOT - METER_TEMP_COOL))


def temp_word(celsius):
    if celsius is None:
        return "No reading"
    return "Cool" if celsius < 50 else "Warm" if celsius < 70 else "Hot" if celsius < 85 else "Very hot"


def load_word(percent):
    if percent is None:
        return "Measuring"
    return "Idle" if percent < 15 else "Steady" if percent < 60 else "Busy"


def power_level(watts):
    return meter_clamp(watts / METER_POWER_FULL)


def hours_text(hours):
    """3.12 hours as '3h 07m'. None when there is no sensible estimate."""
    if hours is None or hours < 0 or hours > 48:
        return None
    minutes = int(round(hours * 60))
    return f"{minutes // 60}h {minutes % 60:02d}m"


