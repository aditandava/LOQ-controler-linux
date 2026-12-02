def _sensor_index(path):
    match = re.search(r"(\d+)", path.name)
    return int(match.group(1)) if match else 0


def cpu_temp_details(sys_root=None):
    """All readable hwmon temperature sensors sorted by chip and sensor index."""
    root = (SYS if sys_root is None else sys_root) / "class/hwmon"
    sensors = []
    for hw in sorted(root.glob("hwmon*"), key=_sensor_index):
        chip = read(hw / "name") or hw.name
        for node in sorted(hw.glob("temp*_input"), key=_sensor_index):
            raw = read_int(node)
            if raw is None:
                continue
            prefix = node.name[:-len("_input")]
            label = read(hw / f"{prefix}_label") or prefix.replace("temp", "Sensor ")
            max_raw = read_int(hw / f"{prefix}_max")
            crit_raw = read_int(hw / f"{prefix}_crit")
            sensors.append({
                "chip": chip,
                "label": label,
                "temp": raw / 1000.0,
                "max": max_raw / 1000.0 if max_raw is not None else None,
                "crit": crit_raw / 1000.0 if crit_raw is not None else None,
            })
    return sensors
