def _bat_wh(bat, key):
    energy = read_int(bat / f"energy_{key}")
    if energy is not None:
        return energy / 1_000_000.0
    charge = read_int(bat / f"charge_{key}")
    volts = read_int(bat / "voltage_now") or read_int(bat / "voltage_min_design")
    if charge is not None and volts is not None:
        return (charge * volts) / 1_000_000_000_000.0
    return None


def battery_details():
    """Detailed hardware/energy specs for the primary battery."""
    bats = batteries()
    if not bats:
        return None
    bat = bats[0]
    volts = read_int(bat / "voltage_now")
    temp = read_int(bat / "temp")
    return {
        "name": bat.name,
        "energy_now": _bat_wh(bat, "now"),
        "energy_full": _bat_wh(bat, "full"),
        "energy_design": _bat_wh(bat, "full_design"),
        "voltage": volts / 1_000_000.0 if volts is not None else None,
        "temp": temp / 10.0 if temp is not None else None,
        "manufacturer": read(bat / "manufacturer"),
        "model": read(bat / "model_name"),
        "technology": read(bat / "technology"),
    }
