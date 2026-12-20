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


def device_rows():
    """Network and sound chips, named from the PCI list."""
    rows = []
    for dev in pci_devices():
        if dev["class"].startswith("0280"):
            label = "Wi-Fi"
        elif dev["class"].startswith("0200"):
            label = "Ethernet"
        elif dev["class"].startswith("0403") or dev["class"].startswith("0401"):
            label = "Sound"
        else:
            continue
        rows.append((label, pci_label(dev)))
    return rows


