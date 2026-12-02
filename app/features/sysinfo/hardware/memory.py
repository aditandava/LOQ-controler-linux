# ----------------------------------------------------------- system information: memory

def memory_rows():
    """Installed memory as the system sees it. The brand of the modules needs root: see memory_modules."""
    values = {}
    try:
        for line in (PROC / "meminfo").read_text().splitlines():
            key, _, rest = line.partition(":")
            values[key] = int(rest.split()[0])
    except (OSError, ValueError, IndexError):
        return []
    rows = [("RAM usable by the system", gib(values["MemTotal"]) if "MemTotal" in values else None),
            ("Swap", gib(values["SwapTotal"]) if values.get("SwapTotal") else None)]
    return [(label, value) for label, value in rows if value]


