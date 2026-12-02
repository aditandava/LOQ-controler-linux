def snapshot(meter, watcher=None, gpu=None):
    return {
        "cpu_temp": cpu_temperature(), "cpu_use": meter.percent(), "memory": memory_info(),
        "gpu_temp": gpu.reading() if gpu else ("none", None),
        "fans": fan_speeds() or (watcher.speeds() if watcher else []), "battery": battery_info(), "ac": on_ac(), "charge": charge_info(),
        "profile": profile_info(), "idle": idle_info(),
        "toggles": toggle_info(), "backlight": backlight_info(), "keyboard": keyboard_info(),
        "display": display_info(), "nvidia": nvidia_state(),
    }


