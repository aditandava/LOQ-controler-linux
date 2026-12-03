def _intel_rc6_load(gpu, card_dir, state):
    dev_dir = gpu["path"]
    rc6 = _first_int([
        card_dir / "gt/gt0/rc6_residency_ms" if card_dir else None,
        card_dir / "power/rc6_residency_ms" if card_dir else None,
        dev_dir / "tile0/gt0/gtidle/idle_residency_ms",
    ])
    if rc6 is None:
        return None
    now = time.monotonic()
    key = f"rc6_{gpu['slot']}"
    prev = state.get(key)
    state[key] = (rc6, now)
    if not prev:
        return None
    prev_rc6, prev_time = prev
    dt_ms = (now - prev_time) * 1000.0
    if dt_ms <= 0 or rc6 < prev_rc6:
        return None
    idle = (rc6 - prev_rc6) / dt_ms
    return max(0.0, min(100.0, (1.0 - idle) * 100.0))


def read_intel_gpu(gpu, state, sys_root=None):
    """Reads Intel i915 / xe GPU load, clocks, and hwmon telemetry from sysfs."""
    root = SYS if sys_root is None else sys_root
    dev_dir = gpu["path"]
    card_dir = (root / "class/drm" / gpu["card"]) if gpu.get("card") else None
    if gpu.get("runtime") == "suspended":
        return {"state": "sleep", "name": gpu_card_name(gpu), "driver": gpu.get("driver"),
                "runtime": "suspended", "load": None}
    load = _intel_rc6_load(gpu, card_dir, state)
    clk_cur = _first_int([
        card_dir / "gt_act_freq_mhz" if card_dir else None,
        card_dir / "gt/gt0/rps_act_freq_mhz" if card_dir else None,
        card_dir / "gt_cur_freq_mhz" if card_dir else None,
        dev_dir / "tile0/gt0/freq0/act_freq",
        dev_dir / "tile0/gt0/freq0/cur_freq",
    ])
    clk_req = _first_int([
        card_dir / "gt_cur_freq_mhz" if card_dir else None,
        card_dir / "gt/gt0/rps_cur_freq_mhz" if card_dir else None,
        dev_dir / "tile0/gt0/freq0/cur_freq",
    ])
    clk_min = _first_int([
        card_dir / "gt_RPn_freq_mhz" if card_dir else None,
        card_dir / "gt_min_freq_mhz" if card_dir else None,
        dev_dir / "tile0/gt0/freq0/rpn_freq",
    ])
    clk_max = _first_int([
        card_dir / "gt_RP0_freq_mhz" if card_dir else None,
        card_dir / "gt_max_freq_mhz" if card_dir else None,
        dev_dir / "tile0/gt0/freq0/rp0_freq",
    ])
    temp, watts, hw_sclk, hw_mclk = _gpu_hwmon_metrics(dev_dir)
    vram_total = read_int(dev_dir / "mem_info_vram_total")
    vram_used = read_int(dev_dir / "mem_info_vram_used")
    vram_u = vram_used / 1_048_576.0 if vram_used is not None else None
    vram_t = vram_total / 1_048_576.0 if vram_total else None
    vram_f = max(0.0, vram_t - vram_u) if (vram_u is not None and vram_t is not None) else None
    return {
        "state": "ok" if (load is not None or clk_cur is not None or hw_sclk is not None) else "none",
        "name": gpu_card_name(gpu),
        "driver": gpu.get("driver"),
        "runtime": gpu.get("runtime"),
        "load": load,
        "clk_cur": float(clk_cur) if clk_cur is not None else hw_sclk,
        "clk_req": float(clk_req) if clk_req is not None else None,
        "clk_min": float(clk_min) if clk_min is not None else None,
        "clk_max": float(clk_max) if clk_max is not None else None,
        "mem_clk_cur": hw_mclk,
        "temp": temp,
        "watts": watts,
        "vram_used": vram_u,
        "vram_free": vram_f,
        "vram_total": vram_t,
        "memory_note": "Shared with system RAM" if not vram_total else None,
    }
