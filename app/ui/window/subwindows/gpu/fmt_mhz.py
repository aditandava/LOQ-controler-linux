def _fmt_mhz(val):
    return "n/a" if val is None else f"{val:.0f} MHz"


def _fmt_mib(mib):
    if mib is None:
        return "n/a"
    return f"{mib / 1024:.2f} GiB" if mib >= 1024 else f"{mib:.0f} MiB"
