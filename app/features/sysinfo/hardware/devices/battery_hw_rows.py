# --------------------------------------- system information: battery, network and sound

def battery_hw_rows():
    """Who made the battery and how big it was when new."""
    for dev in sorted((SYS / "class/power_supply").glob("BAT*")):
        design = read_int(dev / "energy_full_design")
        if design is None:
            charge, volts = read_int(dev / "charge_full_design"), read_int(dev / "voltage_min_design")
            design = charge * volts / 1_000_000 if charge and volts else None
        rows = [("Battery maker", read(dev / "manufacturer")), ("Battery model", read(dev / "model_name")),
                ("Technology", read(dev / "technology")),
                ("Design capacity", f"{design / 1_000_000:.1f} Wh" if design else None)]
        return [(label, value) for label, value in rows if value]
    return []


