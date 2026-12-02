def on_battery():
    for dev in (SYS / "class/power_supply").glob("*"):
        if safe_read(dev / "type") == "Mains":
            return safe_read(dev / "online") == "0"
    return False


