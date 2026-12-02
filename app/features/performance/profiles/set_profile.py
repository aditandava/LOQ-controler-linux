def set_profile(name):
    if name in CHARGER_ONLY and on_ac() is False:
        raise ActionError(f"Plug in the charger to use {PROFILE_LABELS[name]}.")
    if name in ("cooling", "max-power", "ultra-saver"):
        out = helper("power", "profile", name)
        return out or f"Performance mode: {PROFILE_LABELS.get(name, name)}"
    if COOLING_STATE.exists():  # leaving Cooling or Max power restores the saved settings
        out = helper("set", "profile", name)
        return out or f"Performance mode: {PROFILE_LABELS.get(name, name)}"
    node, _ = platform_profile_nodes()
    if name in PPD_NAMES and have("powerprofilesctl"):
        code, _, err = run(["powerprofilesctl", "set", PPD_NAMES[name]])
        if code == 0 and (node is None or read(node) == name):
            return f"Performance mode: {PROFILE_LABELS.get(name, name)}"
        if node is None:
            raise ActionError(err or "power-profiles-daemon refused the change.")
    out = helper("set", "profile", name)
    return out or f"Performance mode: {PROFILE_LABELS.get(name, name)}"


