def _cap_cooling_cpu():
    """Turbo off and low clocks. True when the kernel accepted a global cap."""
    time.sleep(0.5)  # let power daemons react to the mode change before capping the CPU
    cpu_capped = any([
        safe_write(SYS / "devices/system/cpu/intel_pstate/no_turbo", "1"),
        safe_write(SYS / "devices/system/cpu/cpufreq/boost", "0"),
        safe_write(SYS / "devices/system/cpu/intel_pstate/max_perf_pct", "55"),
    ])

    for pol in sorted((SYS / "devices/system/cpu/cpufreq").glob("policy*")):
        govs = (safe_read(pol / "scaling_available_governors") or "").split()
        for g in ("powersave", "conservative", "schedutil"):
            if g in govs and safe_write(pol / "scaling_governor", g):
                break
        epps = (safe_read(pol / "energy_performance_available_preferences") or "").split()
        for e in ("power", "balance_power"):
            if e in epps and safe_write(pol / "energy_performance_preference", e):
                break
        if safe_read(pol / "scaling_driver") != "intel_pstate":
            try:
                mn = int(safe_read(pol / "cpuinfo_min_freq") or 0)
                mx = int(safe_read(pol / "cpuinfo_max_freq") or 0)
                if mx > mn > 0:
                    low = str(max(mn, int(mx * 0.55)))
                    cpu_capped = safe_write(pol / "scaling_max_freq", low) or cpu_capped
            except ValueError:
                pass
    return cpu_capped


