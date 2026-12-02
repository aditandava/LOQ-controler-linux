def _cpu_stat_rows(text):
    rows = {}
    for line in (text or "").splitlines():
        if not line.startswith("cpu"):
            continue
        parts = line.split()
        name = parts[0]
        try:
            vals = [int(v) for v in parts[1:9]]
        except ValueError:
            continue
        if len(vals) >= 4:
            rows[name] = vals
    return rows


def _cpu_frequencies(cpu_root):
    freqs, govs = [], set()
    for cpu_dir in sorted(cpu_root.glob("cpu[0-9]*"), key=_sensor_index):
        freq = read_int(cpu_dir / "cpufreq/scaling_cur_freq")
        if freq:
            freqs.append(freq / 1000.0)
        gov = read(cpu_dir / "cpufreq/scaling_governor")
        if gov:
            govs.add(gov)
    boost = read_int(cpu_root / "cpufreq/boost")
    if boost is None:
        no_turbo = read_int(cpu_root / "intel_pstate/no_turbo")
        if no_turbo is not None:
            boost = 0 if no_turbo else 1
    return freqs, sorted(govs), (bool(boost) if boost is not None else None)


def cpu_load_details(state, proc_root=None, sys_root=None):
    """Per-core load %, user/sys/iowait split, load average, clock speeds and top processes."""
    p_root = PROC if proc_root is None else proc_root
    c_root = (SYS if sys_root is None else sys_root) / "devices/system/cpu"
    rows = _cpu_stat_rows(read(p_root / "stat"))
    prev = state.setdefault("cpu_stat", {})
    cores = []
    breakdown = None
    for name, vals in rows.items():
        old = prev.get(name)
        if old and sum(vals) > sum(old):
            delta = [vals[i] - old[i] for i in range(len(vals))]
            total = sum(delta)
            idle = delta[3] + (delta[4] if len(delta) > 4 else 0)
            busy = max(0.0, min(100.0, (1.0 - idle / total) * 100.0))
            if name == "cpu":
                user_pct = (delta[0] + delta[1]) / total * 100.0
                sys_pct = delta[2] / total * 100.0
                iowait_pct = (delta[4] if len(delta) > 4 else 0) / total * 100.0
                breakdown = {"user": user_pct, "system": sys_pct, "iowait": iowait_pct}
            else:
                cores.append((_sensor_index(Path(name)), busy))
        elif name != "cpu":
            cores.append((_sensor_index(Path(name)), None))
    state["cpu_stat"] = rows
    cores.sort(key=lambda item: item[0])
    load_text = read(p_root / "loadavg") or ""
    load_avg = load_text.split()[:3] if load_text else []
    freqs, govs, boost = _cpu_frequencies(c_root)
    procs = top_cpu_processes(state.setdefault("cpu_proc", {}), proc_root=p_root)
    return {
        "cores": [pct for _, pct in cores],
        "breakdown": breakdown,
        "load_avg": load_avg,
        "avg_mhz": sum(freqs) / len(freqs) if freqs else None,
        "max_mhz": max(freqs) if freqs else None,
        "governor": ", ".join(govs) if govs else None,
        "boost": boost,
        "processes": procs,
    }
