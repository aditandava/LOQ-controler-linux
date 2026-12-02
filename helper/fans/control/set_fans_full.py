def set_fans_full(state):
    """Tries each full-speed interface and returns the name of the one that confirmed it."""
    for node in legion_fan_nodes():
        if safe_write(node, "1") and safe_read(node) == "1":
            return "legion_laptop"
    method = other_method()
    if method:
        before = full_speed_get(method)
        if before is not None:
            state.setdefault("acpi_fan", before)
            if full_speed_set(method, 1):
                return "acpi_call"
    done = False
    for target in wmi_fan_targets():
        top = safe_read(target.with_name(target.name.replace("_target", "_max")))
        if top and safe_write(target, top):
            done = True
    return "lenovo_wmi_other" if done else None


