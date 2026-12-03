def read_nvidia_gpu(gpu, with_procs=False):
    """Queries nvidia-smi (or hwmon fallback) for NVIDIA dGPU load, VRAM, clocks, power, and processes."""
    code, out, _ = run(["nvidia-smi", f"--query-gpu={_NV_FULL_FIELDS}",
                        "--format=csv,noheader,nounits"], timeout=5)
    full = code == 0 and bool(out)
    if not full:
        code, out, _ = run(["nvidia-smi", f"--query-gpu={_NV_CORE_FIELDS}",
                            "--format=csv,noheader,nounits"], timeout=5)
    if code != 0 or not out:
        temp, watts, hw_sclk, hw_mclk = _gpu_hwmon_metrics(gpu["path"])
        return {"state": "ok" if (temp is not None or hw_sclk is not None) else "none",
                "name": gpu_card_name(gpu), "driver": gpu.get("driver"),
                "runtime": gpu.get("runtime"), "load": None,
                "clk_cur": hw_sclk, "mem_clk_cur": hw_mclk, "temp": temp, "watts": watts}
    vals = [v.strip() for v in out.splitlines()[0].split(",")]
    if full and len(vals) >= 18:
        v_total, v_used, v_free = _nv_num(vals[4]), _nv_num(vals[3]), _nv_num(vals[5])
        if v_free is None and v_used is not None and v_total is not None:
            v_free = max(0.0, v_total - v_used)
        pcie = f"Gen {_nv_str(vals[15])} x{_nv_str(vals[16])}" if _nv_str(vals[15]) and _nv_str(vals[16]) else None
        data = {
            "state": "ok", "name": _nv_str(vals[0]) or gpu_card_name(gpu),
            "load": _nv_num(vals[1]), "mem_load": _nv_num(vals[2]),
            "vram_used": v_used, "vram_total": v_total, "vram_free": v_free,
            "clk_cur": _nv_num(vals[6]), "clk_max": _nv_num(vals[7]),
            "mem_clk_cur": _nv_num(vals[8]), "mem_clk_max": _nv_num(vals[9]),
            "sm_clk": _nv_num(vals[10]), "temp": _nv_num(vals[11]),
            "watts": _nv_num(vals[12]), "power_limit": _nv_num(vals[13]),
            "pstate": _nv_str(vals[14]), "pcie": pcie,
            "driver": _nv_str(vals[17]) or gpu.get("driver"),
            "runtime": gpu.get("runtime"),
        }
    elif len(vals) >= 10:
        v_used, v_total = _nv_num(vals[2]), _nv_num(vals[3])
        v_free = max(0.0, v_total - v_used) if (v_used is not None and v_total is not None) else None
        data = {
            "state": "ok", "name": _nv_str(vals[0]) or gpu_card_name(gpu),
            "load": _nv_num(vals[1]), "vram_used": v_used,
            "vram_total": v_total, "vram_free": v_free,
            "clk_cur": _nv_num(vals[4]), "clk_max": _nv_num(vals[5]),
            "mem_clk_cur": _nv_num(vals[6]), "mem_clk_max": _nv_num(vals[7]),
            "temp": _nv_num(vals[8]), "watts": _nv_num(vals[9]),
            "driver": gpu.get("driver"), "runtime": gpu.get("runtime"),
        }
    else:
        return {"state": "none", "name": gpu_card_name(gpu), "driver": gpu.get("driver"),
                "runtime": gpu.get("runtime"), "load": None}
    if with_procs:
        data["processes"] = _nvidia_processes()
    return data
