def oc_value(text, axis):
    try:
        value = int(text)
    except ValueError:
        raise Fail("Offsets must be whole numbers (MHz).")
    low, high = OC_LIMITS[axis]
    if not low <= value <= high:
        raise Fail(f"The {axis} offset must be between {low} and {high} MHz.")
    return value


def set_overclock(gpc, mem):
    """Sets the GPU and memory clock offsets (MHz). Everything is checked first, read back afterwards, and
    undone when it does not hold. An overclocked GPU is kept awake (persistence mode), because the driver
    forgets the offsets when the GPU powers down. Stock (0, 0) puts persistence mode back to off."""
    wanted = {"gpc": oc_value(gpc, "gpc"), "mem": oc_value(mem, "mem")}
    stock = not any(wanted.values())
    with Nvml() as gpu:
        before = {axis: gpu.offset(axis) for axis in wanted}
        for axis, value in wanted.items():
            low, high = gpu.offset_range(axis)
            if not low <= value <= high:
                raise Fail(f"This GPU allows the {axis} offset only between {low} and {high} MHz.")
        try:
            if not stock:
                with contextlib.suppress(Fail):  # without it the offsets may be dropped; the check below tells
                    gpu.set_persistence(True)
            for axis, value in wanted.items():
                gpu.set_offset(axis, value)
            if any(gpu.offset(axis) != value for axis, value in wanted.items()):
                raise Fail("The driver did not keep the offsets.")
        except Fail:
            for axis, value in before.items():
                with contextlib.suppress(Fail):
                    gpu.set_offset(axis, value)
            raise
        if stock:
            with contextlib.suppress(Fail):
                gpu.set_persistence(False)
    time.sleep(0.3)
    with Nvml() as gpu:  # a new session: did the offsets survive the driver being released?
        held = all(gpu.offset(axis) == value for axis, value in wanted.items())
        if not held:
            raise Fail("The offsets were applied but the driver dropped them when it was released. "
                       "Run: sudo nvidia-smi -pm 1  and try again.")
    print(f"GPU clock offset {wanted['gpc']:+d} MHz, memory {wanted['mem']:+d} MHz")
