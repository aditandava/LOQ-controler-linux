# ---------------------------------------------------------------------- battery

def batteries():
    found = []
    for dev in sorted((SYS / "class/power_supply").glob("*")):
        if read(dev / "type") == "Battery" and dev.name.startswith("BAT"):
            found.append(dev)
    return found


