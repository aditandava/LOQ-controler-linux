def lid_info():
    """What closing the lid and pressing the power button do now, from the running systemd-logind. None on a machine without
    a lid or without logind, so the card stays hidden there."""
    if not have("busctl") or not has_lid():
        return None
    code, out, _ = run(["busctl", "get-property", *LOGIND_BUS, *LID_PROPS], timeout=3)
    values = re.findall(r'^s "([^"]*)"$', out, re.M)
    if code != 0 or len(values) != len(LID_PROPS):
        return None
    battery, ac, _docked, button = values
    slow = lid_slow_facts()
    choices = [c for c in LID_CHOICES
               if c != "hibernate" or slow["hibernate"] or "hibernate" in (battery, ac, button)]
    return {
        "battery": battery if battery in LID_CHOICES else None,
        "ac": ac if ac in LID_CHOICES else None,
        "button": button if button in LID_CHOICES else None,
        "options": [(c, LID_LABELS[c]) for c in choices],
        "note": lid_note(values, slow["hibernate"], slow["hypr"]),
    }
