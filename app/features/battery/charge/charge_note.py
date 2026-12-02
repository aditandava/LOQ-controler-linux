def charge_note(charge, battery, ac):
    """Explains the selected mode and what the battery is really doing."""
    if charge["note"]:
        return charge["note"]
    active = charge["active"]
    if active is None:
        return "The current charging mode could not be read."
    level = battery["capacity"] if battery else None
    if active == "Long_Life":
        text = "Battery care: stops at a Lenovo firmware limit (about 80% on many LOQ models)."
    else:
        text = ("Rapid charge: goes to 100%, faster mainly at lower levels." if active == "Fast"
                else "Full charge: goes to 100%.")
        if ac is False:
            text += " Plug in the charger."
        elif level is not None and level < 95 and battery["status"] != "Charging":
            text += " Not charging: unplug the charger for 10 seconds, then plug it in again."
    if level is not None:
        text += f"\nNow: {level}% · {battery['status']}"
    return text


def set_charge(mode):
    helper("set", "charge", mode)
    return f"Charging mode: {CHARGE_LABELS.get(mode, mode)}"


