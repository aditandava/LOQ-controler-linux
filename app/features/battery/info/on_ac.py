def on_ac():
    for dev in (SYS / "class/power_supply").glob("*"):
        if read(dev / "type") == "Mains":
            return read(dev / "online") == "1"
    return None


