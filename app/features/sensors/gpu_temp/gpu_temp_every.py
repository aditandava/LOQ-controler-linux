# ------------------------------------------------------------- GPU temperature

GPU_TEMP_EVERY = 15.0  # seconds between nvidia-smi calls, so that the GPU can still fall asleep


def hwmon_gpu_temperature():
    """°C from a kernel sensor labelled GPU (for example legion_laptop), or None."""
    for label in (SYS / "class/hwmon").glob("hwmon*/temp*_label"):
        if "gpu" in (read(label) or "").lower():
            value = read_int(label.with_name(label.name.replace("_label", "_input")))
            if value is not None and value > 0:
                return value / 1000
    return None


