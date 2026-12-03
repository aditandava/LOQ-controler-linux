def _rapl_package_watts(state, sys_root):
    energy = read_int(sys_root / "class/powercap/intel-rapl:0/energy_uj")
    if energy is None:
        return None
    now = time.monotonic()
    prev = state.get("rapl")
    state["rapl"] = (energy, now)
    if not prev:
        return None
    prev_energy, prev_time = prev
    dt = now - prev_time
    if dt <= 0 or energy < prev_energy:
        return None
    return (energy - prev_energy) / 1_000_000.0 / dt


def _hwmon_cpu_watts(sys_root):
    for hw in sorted((sys_root / "class/hwmon").glob("hwmon*")):
        if read(hw / "name") in ("k10temp", "zenpower", "amd_energy"):
            for name in ("power1_average", "power1_input"):
                uw = read_int(hw / name)
                if uw is not None:
                    return uw / 1_000_000.0
    return None


def power_details(state, sys_root=None):
    """Reads CPU package power if exposed to the current user (never requires root)."""
    root = SYS if sys_root is None else sys_root
    cpu_watts = _rapl_package_watts(state, root)
    if cpu_watts is None:
        cpu_watts = _hwmon_cpu_watts(root)
    return {"cpu_watts": cpu_watts}
