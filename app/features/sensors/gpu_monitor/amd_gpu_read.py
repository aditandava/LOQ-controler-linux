def _parse_pp_dpm(text):
    if not text:
        return None, None, None
    cur = None
    vals = []
    for line in text.splitlines():
        m = re.search(r"(\d+)\s*mhz", line, re.IGNORECASE)
        if not m:
            continue
        mhz = float(m.group(1))
        vals.append(mhz)
        if "*" in line:
            cur = mhz
    if not vals:
        return None, None, None
    return cur, min(vals), max(vals)


def read_amd_gpu(gpu):
    """Reads AMD amdgpu load, DPM clocks, hwmon sensors, and UMA/VRAM from sysfs."""
    if gpu.get("runtime") == "suspended":
        return {"state": "sleep", "name": gpu_card_name(gpu), "driver": gpu.get("driver"),
                "runtime": "suspended", "load": None}
    dev_dir = gpu["path"]
    load = read_int(dev_dir / "gpu_busy_percent")
    mem_load = read_int(dev_dir / "mem_busy_percent")
    clk_cur, clk_min, clk_max = _parse_pp_dpm(read(dev_dir / "pp_dpm_sclk"))
    mclk_cur, mclk_min, mclk_max = _parse_pp_dpm(read(dev_dir / "pp_dpm_mclk"))
    temp, watts, hw_sclk, hw_mclk = _gpu_hwmon_metrics(dev_dir)
    if clk_cur is None:
        clk_cur = hw_sclk
    if mclk_cur is None:
        mclk_cur = hw_mclk
    vram_total = read_int(dev_dir / "mem_info_vram_total")
    vram_used = read_int(dev_dir / "mem_info_vram_used")
    gtt_total = read_int(dev_dir / "mem_info_gtt_total")
    gtt_used = read_int(dev_dir / "mem_info_gtt_used")
    mem_note = None
    if vram_total:
        uma = (f"{vram_used / 1_048_576:.0f} / {vram_total / 1_048_576:.0f} MiB UMA"
               if vram_used is not None else f"{vram_total / 1_048_576:.0f} MiB UMA")
        if gtt_total and gtt_used is not None:
            uma += f" + {gtt_used / 1_073_741_824:.1f} / {gtt_total / 1_073_741_824:.1f} GiB GTT"
        mem_note = uma
    vram_u = vram_used / 1_048_576.0 if vram_used is not None else None
    vram_t = vram_total / 1_048_576.0 if vram_total else None
    vram_f = max(0.0, vram_t - vram_u) if (vram_u is not None and vram_t is not None) else None
    return {
        "state": "ok" if (load is not None or clk_cur is not None) else "none",
        "name": gpu_card_name(gpu),
        "driver": gpu.get("driver"),
        "runtime": gpu.get("runtime"),
        "load": float(load) if load is not None else None,
        "mem_load": float(mem_load) if mem_load is not None else None,
        "clk_cur": clk_cur,
        "clk_min": clk_min,
        "clk_max": clk_max,
        "mem_clk_cur": mclk_cur,
        "mem_clk_min": mclk_min,
        "mem_clk_max": mclk_max,
        "temp": temp,
        "watts": watts,
        "vram_used": vram_u,
        "vram_free": vram_f,
        "vram_total": vram_t,
        "memory_note": mem_note,
    }
