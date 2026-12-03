def memory_details(proc_root=None):
    """Detailed RAM & swap breakdown from /proc/meminfo plus top RSS processes."""
    root = PROC if proc_root is None else proc_root
    values = {}
    for line in (read(root / "meminfo") or "").splitlines():
        key, _, rest = line.partition(":")
        parts = rest.split()
        if parts:
            try:
                values[key] = int(parts[0]) / 1_048_576.0
            except ValueError:
                pass
    if "MemTotal" not in values or "MemAvailable" not in values:
        return None
    total = values["MemTotal"]
    avail = values["MemAvailable"]
    free = values.get("MemFree", 0.0)
    cached = values.get("Cached", 0.0) + values.get("SReclaimable", 0.0)
    buffers = values.get("Buffers", 0.0)
    slab = values.get("Slab", 0.0)
    swap_total = values.get("SwapTotal", 0.0)
    swap_free = values.get("SwapFree", 0.0)
    swaps = read(root / "swaps") or ""
    zram = "zram" in swaps
    return {
        "total": total,
        "used": max(0.0, total - avail),
        "available": avail,
        "free": free,
        "cached": cached,
        "buffers": buffers,
        "slab": slab,
        "swap_total": swap_total,
        "swap_used": max(0.0, swap_total - swap_free),
        "zram": zram,
        "processes": top_memory_processes(proc_root=root),
    }
