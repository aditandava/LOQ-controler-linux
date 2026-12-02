def detail_snapshot(keys, state):
    """Collects detailed telemetry only for currently open sub-windows."""
    if not keys:
        return {}
    details = {}
    if "cpu_temp" in keys:
        details["cpu_temp"] = cpu_temp_details()
    if "cpu_use" in keys:
        details["cpu_use"] = cpu_load_details(state)
    if "memory" in keys:
        details["memory"] = memory_details()
    if "battery" in keys:
        details["battery"] = battery_details()
    if "watts" in keys:
        details["watts"] = power_details(state)
    return details
