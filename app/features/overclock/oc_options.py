def oc_options(axis, info, picked):
    """The buttons for one offset: the steps the driver allows, plus the current value when it is not a step."""
    low, high = info[axis]["min"], info[axis]["max"]
    values = [v for v in OC_STEPS[axis] if low <= v <= high]
    for extra in (info[axis]["offset"], picked):
        if extra not in values:
            values.append(extra)
    return [(v, "Stock" if v == 0 else f"{v:+d}") for v in sorted(values)]


def oc_summary(info):
    """One line saying what is set now and what the driver allows."""
    now = f"GPU {info['gpc']['offset']:+d} MHz, memory {info['mem']['offset']:+d} MHz."
    allowed = (f"Driver allows {info['gpc']['min']:+d} to {info['gpc']['max']:+d} (GPU), "
               f"{info['mem']['min']:+d} to {info['mem']['max']:+d} (memory).")
    keep = {True: "GPU kept awake.", False: "GPU may sleep, which drops the offsets.", None: ""}[info.get("persistence")]
    return " ".join(part for part in (now, allowed, keep) if part)
