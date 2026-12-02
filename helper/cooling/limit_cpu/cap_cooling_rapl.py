def _cap_cooling_rapl():
    """Lowers the Intel package power limits (PL1 / PL2)."""
    for cap in sorted((SYS / "class/powercap").glob("intel-rapl*")):
        if cap.name.count(":") > 1:
            continue
        if (cap / "constraint_0_power_limit_uw").exists():
            try:
                mx0 = int(safe_read(cap / "constraint_0_max_power_uw") or 0)
                pl1 = 25_000_000 if mx0 <= 0 else max(15_000_000, min(25_000_000, mx0))
                safe_write(cap / "constraint_0_power_limit_uw", str(pl1))
            except ValueError:
                pass
        if (cap / "constraint_1_power_limit_uw").exists():
            try:
                mx1 = int(safe_read(cap / "constraint_1_max_power_uw") or 0)
                pl2 = 35_000_000 if mx1 <= 0 else max(20_000_000, min(35_000_000, mx1))
                safe_write(cap / "constraint_1_power_limit_uw", str(pl2))
            except ValueError:
                pass


