def classify_listener(block):
    low = block.lower()
    if "suspend" in low:
        return "suspend"
    if "dpms" in low:
        return "dpms"
    if "lock" in low:
        return "lock"
    if "brightnessctl" in low:
        return "dim"
    return "other"


