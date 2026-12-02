def ideapad_dir():
    found = sorted((SYS / "bus/platform/drivers/ideapad_acpi").glob("VPC2004:*"))
    return found[0] if found else None


def charge_info():
    """Returns {"options": [...], "active": name or None, "note": str} or None."""
    for bat in batteries():
        node = bat / "charge_types"
        if not node.exists():
            continue
        text = read(node)
        if text is None:
            return {"options": ["Long_Life", "Standard", "Fast"], "active": None,
                    "note": "The firmware reports conflicting charge modes (seen after hibernate). "
                            "Choose a mode to repair it."}
        active = re.search(r"\[([^\]]+)\]", text)
        options = [o for o in text.replace("[", "").replace("]", "").split() if o in CHARGE_LABELS]
        if options:
            return {"options": options, "active": active.group(1) if active else None, "note": ""}
    dev = ideapad_dir()
    if dev and (dev / "conservation_mode").exists():
        value = read(dev / "conservation_mode")
        active = {"1": "Long_Life", "0": "Standard"}.get(value)
        return {"options": ["Long_Life", "Standard"], "active": active, "note": ""}
    return None


