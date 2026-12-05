def snapshot(meter, watcher=None, gpu=None, detail_keys=None, detail_state=None, gpu_monitor=None):
    data = {
        "cpu_temp": cpu_temperature(), "cpu_use": meter.percent(), "memory": memory_info(),
        "gpu_temp": gpu.reading() if gpu else ("none", None),
        "fans": fan_speeds() or (watcher.speeds() if watcher else []), "battery": battery_info(), "ac": on_ac(), "charge": charge_info(),
        "profile": profile_info(), "idle": idle_info(), "lid": lid_info(), "locks": key_lock_info(),
        "toggles": toggle_info(), "backlight": backlight_info(), "keyboard": keyboard_info(),
        "display": display_info(), "nvidia": nvidia_state(),
    }
    if gpu_monitor is not None:
        data["gpus"] = gpu_monitor.reading(detail_keys=detail_keys)
    if detail_keys:
        data["details"] = detail_snapshot(detail_keys, detail_state if detail_state is not None else {})
    return data
