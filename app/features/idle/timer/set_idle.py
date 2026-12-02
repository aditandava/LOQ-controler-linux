def set_idle(minutes):
    if not have("hypridle"):
        raise ActionError("hypridle is not installed.")
    minutes = int(minutes)
    if minutes not in IDLE_PRESETS:
        raise ActionError("Unsupported sleep timer value.")
    if minutes == 0:
        stop_hypridle()
        return "Sleep timer: Never (hypridle stopped)"

    _, dim_s, lock_s, dpms_s, susp_s = IDLE_PRESETS[minutes]
    stage_map = {"dim": dim_s, "lock": lock_s, "dpms": dpms_s, "suspend": susp_s}
    fallback_order = [dim_s, lock_s, dpms_s, susp_s]

    text = ensure_hypridle_conf()
    idx = 0

    def repl(match):
        nonlocal idx
        block = match.group(0)
        kind = classify_listener(block)
        new_timeout = stage_map.get(kind, fallback_order[min(idx, len(fallback_order) - 1)])
        idx += 1
        return re.sub(r"(timeout\s*=\s*)\d+", rf"\g<1>{new_timeout}", block, count=1)

    updated, count = re.subn(r"listener\s*\{[^}]*\}", repl, text, flags=re.S)
    if count == 0:
        updated = DEFAULT_HYPRIDLE_TEMPLATE
        updated = re.sub(r"listener\s*\{[^}]*\}", repl, updated, flags=re.S)
    elif "suspend" not in updated.lower():
        updated = updated.rstrip() + f"\n\nlistener {{\n    timeout = {susp_s}\n    on-timeout = systemctl suspend\n}}\n"

    try:
        HYPRIDLE_CONF.write_text(updated)
    except OSError as err:
        raise ActionError(f"Could not write {HYPRIDLE_CONF}: {err}")

    restart_hypridle()
    return f"Sleep timer set to {minutes} min (dim {dim_s // 60}m, lock {lock_s // 60}m, sleep {minutes}m)"


