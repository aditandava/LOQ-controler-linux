# ----------------------------------------------------------------------- sensors

def cpu_temperature():
    for hw in (SYS / "class/hwmon").glob("hwmon*"):
        if read(hw / "name") in ("coretemp", "k10temp"):
            value = read_int(hw / "temp1_input")
            if value is not None:
                return value / 1000
    return None


def fan_speeds():
    speeds = []
    for node in sorted((SYS / "class/hwmon").glob("hwmon*/fan*_input")):
        value = read_int(node)
        if value is not None:
            speeds.append(value)
    return speeds


