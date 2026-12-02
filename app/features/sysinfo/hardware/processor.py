# -------------------------------------------------------- system information: processor

def cpu_rows(text=None, root=None):
    """The processor: model, cores, threads, clock and caches."""
    text = (PROC / "cpuinfo").read_text(errors="replace") if text is None else text
    root = SYS / "devices/system/cpu" if root is None else root
    blocks = [b for b in text.split("\n\n") if "processor" in b]
    if not blocks:
        return []
    fields = {}
    for line in blocks[0].splitlines():
        key, _, value = line.partition(":")
        fields.setdefault(key.strip(), value.strip())
    cores, sockets = set(), set()
    for block in blocks:
        ids = dict((k.strip(), v.strip()) for k, _, v in (l.partition(":") for l in block.splitlines()))
        sockets.add(ids.get("physical id", "0"))
        cores.add((ids.get("physical id", "0"), ids.get("core id", ids.get("processor", "0"))))
    top = read_int(root / "cpu0/cpufreq/cpuinfo_max_freq")
    caches = {}
    for index in sorted((root / "cpu0/cache").glob("index*")):
        level, kind, size = read(index / "level"), read(index / "type"), read(index / "size")
        if level and size and kind != "Instruction":
            caches[f"L{level}"] = cache_text(size)
    rows = [("Processor", fields.get("model name") or fields.get("Hardware") or fields.get("vendor_id")),
            ("Vendor", fields.get("vendor_id")),
            ("Cores / threads", f"{len(cores)} cores, {len(blocks)} threads"),
            ("Sockets", str(len(sockets)) if len(sockets) > 1 else None),
            ("Top speed", f"{top / 1_000_000:.2f} GHz" if top else None),
            ("Cache", ", ".join(f"{k} {v}" for k, v in sorted(caches.items())) or None),
            ("Architecture", os.uname().machine)]
    return [(label, value) for label, value in rows if value]


