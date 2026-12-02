def cooling_available():
    node, _ = platform_profile_nodes()
    if node is not None or have("powerprofilesctl"):
        return True
    if any((SYS / "devices/system/cpu/cpufreq").glob("policy*")):
        return True
    if any((SYS / "class/powercap").glob("intel-rapl*")):
        return True
    dev = ideapad_dir()
    return bool(dev and (dev / "fan_mode").exists())


def override_state(sys_profile=None):
    """The helper's record of an active Cooling (or substitute Max power) mode, else None."""
    try:
        data = json.loads(read(COOLING_STATE) or "")
    except ValueError:
        return None
    applied = data.get("applied_profile")
    if sys_profile is not None and applied is not None and sys_profile != applied:
        return None
    return data


