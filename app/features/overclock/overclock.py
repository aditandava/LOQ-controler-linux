def read_overclock():
    """The clock offsets and the range the driver allows. Wakes the GPU, so only on request."""
    out = helper("oc-read")
    try:
        info = json.loads(out)
        for axis in OC_TITLES:
            info[axis] = {key: int(info[axis][key]) for key in ("offset", "min", "max")}
    except (ValueError, KeyError, TypeError):
        raise ActionError("Could not read the GPU clock offsets.")
    return info


def set_overclock(gpc, mem):
    helper("oc", str(gpc), str(mem))
    if gpc == 0 and mem == 0:
        return "GPU clocks back to stock"
    return f"GPU clock offset {gpc:+d} MHz, memory {mem:+d} MHz"
