def lid_note(settings, hibernate, hypr):
    """Short remarks under the lid buttons: what is set, and what to watch out for."""
    battery, ac, docked, button = settings
    lines = []
    for where, value in (("battery", battery), ("ac", ac), ("button", button)):
        if value not in LID_CHOICES:
            lines.append(f"{LID_WHERE[where]} is set to {LID_LABELS.get(value, value)}. Set outside LOQ Center; "
                         "pick a button to replace it.")
    if "poweroff" in (battery, ac):
        lines.append("Power off shuts everything down at once: save your work before closing the lid.")
    if "ignore" in (battery, ac):
        lines.append("With Do nothing the laptop keeps running shut. In a bag it can get hot.")
    lines.append(f"With an external screen connected: {LID_LABELS.get(docked, docked)} (systemd's own rule).")
    if hypr:
        lines.append(f"Your Hyprland config ({hypr}) has its own lid or power-button rule. It runs as well.")
    return "\n".join(lines)
