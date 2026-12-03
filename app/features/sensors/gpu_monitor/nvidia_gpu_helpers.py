_NV_FULL_FIELDS = (
    "name,utilization.gpu,utilization.memory,memory.used,memory.total,memory.free,"
    "clocks.current.graphics,clocks.max.graphics,clocks.current.memory,clocks.max.memory,"
    "clocks.current.sm,temperature.gpu,power.draw,power.default_limit,pstate,"
    "pcie.link.gen.current,pcie.link.width.current,driver_version"
)
_NV_CORE_FIELDS = (
    "name,utilization.gpu,memory.used,memory.total,"
    "clocks.current.graphics,clocks.max.graphics,clocks.current.memory,clocks.max.memory,"
    "temperature.gpu,power.draw"
)


def _nv_num(text):
    text = (text or "").strip()
    if not text or text.startswith("[") or text in ("N/A", "nan", "NaN"):
        return None
    try:
        return float(text)
    except ValueError:
        return None


def _nv_str(text):
    text = (text or "").strip()
    return None if (not text or text.startswith("[") or text == "N/A") else text


def _nvidia_processes():
    code, out, _ = run(["nvidia-smi", "pmon", "-c", "1", "-s", "m"], timeout=5)
    procs = {}
    if code == 0 and out:
        cols = None
        for line in out.splitlines():
            line = line.strip()
            if not line:
                continue
            if line.startswith("#"):
                hdr = line.lstrip("#").split()
                if "pid" in hdr and "command" in hdr:
                    cols = {name: idx for idx, name in enumerate(hdr)}
                continue
            parts = line.split()
            pid_i = cols["pid"] if cols and "pid" in cols else 1
            type_i = cols["type"] if cols and "type" in cols else 2
            fb_i = cols["fb"] if cols and "fb" in cols else (3 if len(parts) >= 6 else None)
            cmd_i = cols["command"] if cols and "command" in cols else (len(parts) - 1)
            if len(parts) <= max(pid_i, type_i, cmd_i):
                continue
            try:
                pid = int(parts[pid_i])
            except ValueError:
                continue
            fb = (_nv_num(parts[fb_i]) or 0.0) if (fb_i is not None and fb_i < len(parts)) else 0.0
            kind = parts[type_i]
            cmd = " ".join(parts[cmd_i:])
            prev = procs.get(pid)
            if prev is None or fb > prev["mib"]:
                procs[pid] = {"pid": pid, "name": cmd, "kind": kind, "mib": fb}
    if not procs:
        code, out, _ = run(["nvidia-smi", "--query-compute-apps=pid,process_name,used_gpu_memory",
                            "--format=csv,noheader,nounits"], timeout=5)
        if code == 0 and out:
            for line in out.splitlines():
                vals = [v.strip() for v in line.split(",")]
                if len(vals) >= 3:
                    try:
                        pid = int(vals[0])
                    except ValueError:
                        continue
                    mib = _nv_num(vals[2]) or 0.0
                    procs[pid] = {"pid": pid, "name": vals[1].rsplit("/", 1)[-1], "kind": "C", "mib": mib}
    return sorted(procs.values(), key=lambda p: p["mib"], reverse=True)
