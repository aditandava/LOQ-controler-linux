def _first_int(paths):
    for p in paths:
        if p is not None:
            val = read_int(p)
            if val is not None:
                return val
    return None


def _gpu_hwmon_metrics(dev_path):
    temp = watts = sclk = mclk = None
    for hw in sorted((dev_path / "hwmon").glob("hwmon*")):
        t = read_int(hw / "temp1_input")
        if t is not None and temp is None:
            temp = t / 1000.0
        p = read_int(hw / "power1_average")
        if p is None:
            p = read_int(hw / "power1_input")
        if p is not None and watts is None:
            watts = p / 1_000_000.0
        f1 = read_int(hw / "freq1_input")
        if f1 is not None and sclk is None:
            sclk = f1 / 1_000_000.0
        f2 = read_int(hw / "freq2_input")
        if f2 is not None and mclk is None:
            mclk = f2 / 1_000_000.0
    return temp, watts, sclk, mclk
