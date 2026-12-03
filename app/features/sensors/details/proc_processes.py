def _proc_entries(proc_root):
    for entry in proc_root.iterdir():
        if entry.name.isdigit():
            yield entry


def _read_comm(entry):
    name = read(entry / "comm")
    if name:
        return name
    cmdline = read(entry / "cmdline")
    return cmdline.split("\x00")[0].rsplit("/", 1)[-1] if cmdline else entry.name


def top_memory_processes(limit=5, proc_root=None):
    """Top resident-memory processes from /proc without spawning subprocesses."""
    root = PROC if proc_root is None else proc_root
    page_mib = os.sysconf("SC_PAGE_SIZE") / 1_048_576
    rows = []
    for entry in _proc_entries(root):
        statm = read(entry / "statm")
        if not statm:
            continue
        parts = statm.split()
        if len(parts) < 2:
            continue
        try:
            rss_mib = int(parts[1]) * page_mib
        except ValueError:
            continue
        if rss_mib > 0:
            rows.append((rss_mib, int(entry.name), _read_comm(entry)))
    rows.sort(reverse=True)
    return [{"pid": pid, "name": name, "mib": mib} for mib, pid, name in rows[:limit]]


def top_cpu_processes(prev_state, limit=5, proc_root=None):
    """Top CPU processes from /proc/<pid>/stat deltas; mutates prev_state in place."""
    root = PROC if proc_root is None else proc_root
    now = time.monotonic()
    hz = os.sysconf("SC_CLK_TCK")
    cpus = max(1, os.cpu_count() or 1)
    prev_map = prev_state.get("procs", {})
    prev_time = prev_state.get("time")
    dt = now - prev_time if prev_time is not None and now > prev_time else None
    current, rows = {}, []
    for entry in _proc_entries(root):
        text = read(entry / "stat")
        if not text:
            continue
        rparen = text.rfind(")")
        if rparen < 0:
            continue
        fields = text[rparen + 2:].split()
        if len(fields) < 13:
            continue
        try:
            pid = int(entry.name)
            ticks = int(fields[11]) + int(fields[12])
        except ValueError:
            continue
        current[pid] = ticks
        if dt and pid in prev_map and ticks >= prev_map[pid]:
            pct = ((ticks - prev_map[pid]) / hz) / (dt * cpus) * 100.0
            if pct >= 0.05:
                rows.append((pct, pid, text[text.find("(") + 1:rparen]))
    prev_state["procs"] = current
    prev_state["time"] = now
    rows.sort(reverse=True)
    return [{"pid": pid, "name": name, "pct": min(100.0, pct)} for pct, pid, name in rows[:limit]]
