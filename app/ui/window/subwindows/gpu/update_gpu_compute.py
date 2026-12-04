class SubGpuComputeMixin:
    def _update_gpu_compute(self, view, key, info, mode, history):
        state = info.get("state") if info else "off"
        load = info.get("load") if info else None
        if state == "sleep":
            view["value"].set_text("Sleep")
            view["pill"].set_text("Sleeping")
        elif state == "off":
            view["value"].set_text("Off")
            view["pill"].set_text("Off")
        elif load is None:
            msg = "Measuring" if key == "igpu" and info and info.get("driver") in ("i915", "xe") else "No reading"
            view["value"].set_text("n/a")
            view["pill"].set_text(msg)
        else:
            view["value"].set_text(f"{load:.1f} %")
            view["pill"].set_text(load_word(load))
        view["summary"].set_text(subwin_summary_text(history.summary(key), "{:.0f}", "%"))
        view["spark"].set_series(history.series(key), subwin_color(key))

        clk_key = f"{key}_clk"
        clk_cur = info.get("clk_cur") if info else None
        clk_max = info.get("clk_max") if info else None
        self._update_clock_card(view, key, clk_key, clk_cur, clk_max, state, history)

        rows = []
        if info:
            rows.append(("GPU", info.get("name") or "GPU"))
            if mode:
                rows.append(("Active mode", _GPU_MODE_WORDS.get(mode, mode)))
            if info.get("driver"):
                rows.append(("Driver", info["driver"]))
            if info.get("runtime"):
                rt = "Suspended (D3cold)" if info["runtime"] == "suspended" else info["runtime"]
                rows.append(("Power state", rt))
            if state == "ok":
                if clk_cur is not None or info.get("clk_req") is not None:
                    clk_line = _fmt_mhz(clk_cur)
                    if info.get("clk_req") is not None:
                        clk_line += f"  (req {info['clk_req']:.0f} MHz)"
                    rows.append(("Core clock", clk_line))
                if info.get("clk_min") is not None or clk_max is not None:
                    lo = _fmt_mhz(info.get("clk_min")) if info.get("clk_min") is not None else "—"
                    hi = _fmt_mhz(clk_max) if clk_max is not None else "—"
                    rows.append(("Core clock range", f"{lo} – {hi}"))
                if info.get("sm_clk") is not None:
                    rows.append(("SM clock", _fmt_mhz(info["sm_clk"])))
                if info.get("mem_clk_cur") is not None:
                    m_line = _fmt_mhz(info["mem_clk_cur"])
                    if info.get("mem_clk_max") is not None:
                        m_line += f"  /  {info['mem_clk_max']:.0f} MHz max"
                    rows.append(("Memory clock", m_line))
                if info.get("mem_load") is not None:
                    rows.append(("Memory controller load", f"{info['mem_load']:.0f} %"))
                if info.get("temp") is not None:
                    rows.append(("Temperature", f"{info['temp']:.1f} °C"))
                if info.get("watts") is not None:
                    w_line = f"{info['watts']:.1f} W"
                    if info.get("power_limit") is not None:
                        w_line += f"  /  {info['power_limit']:.0f} W limit"
                    rows.append(("Power draw", w_line))
                if info.get("pstate"):
                    rows.append(("Performance state", info["pstate"]))
                if info.get("pcie"):
                    rows.append(("PCIe link", info["pcie"]))
                if info.get("memory_note"):
                    rows.append(("Graphics memory", info["memory_note"]))
                elif info.get("vram_total") is not None and info.get("vram_used") is not None:
                    rows.append(("VRAM", f"{_fmt_mib(info['vram_used'])} / {_fmt_mib(info['vram_total'])}"))
        subwin_fill_grid(self, view["info_grid"], rows)
        self._update_gpu_procs(view, info, state)
