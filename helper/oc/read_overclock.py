def read_overclock():
    """Prints the clock offsets, the range the driver allows and the persistence mode as JSON.
    This wakes the GPU, so it only runs when the user asks."""
    with Nvml() as gpu:
        info = {}
        for axis in OC_LIMITS:
            low, high = gpu.offset_range(axis)
            info[axis] = {"offset": gpu.offset(axis), "min": low, "max": high}
        try:
            info["persistence"] = gpu.persistence()
        except Fail:
            info["persistence"] = None
    print(json.dumps(info))
