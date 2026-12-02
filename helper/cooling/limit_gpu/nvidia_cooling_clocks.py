def _nvidia_cooling_clocks():
    """Returns a 'min,cap' graphics clock string from supported clocks, or '210,900' fallback."""
    q = nvidia_smi("--query-supported-clocks=gr", "--format=csv,noheader,nounits")
    if q and q.returncode == 0:
        clocks = []
        for line in (q.stdout or "").splitlines():
            m = re.fullmatch(r"(\d+)(?:\s*MHz)?", line.strip(), re.IGNORECASE)
            if m and int(m[1]) > 0:
                clocks.append(int(m[1]))
        if clocks:
            clocks = sorted(set(clocks))
            low = clocks[0]
            high = max((c for c in clocks if c <= 900), default=low)
            return f"{low},{high}"
    return "210,900"


