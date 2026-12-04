class SubGpuVramMixin:
    def update_sub_vram(self, view, data, history):
        gpus = data.get("gpus") or {}
        vram = gpus.get("vram")
        state = vram.get("state") if vram else "off"
        pct = vram.get("pct") if vram else None
        if state == "sleep":
            view["value"].set_text("Sleep")
            view["pill"].set_text("Sleeping")
        elif state == "off":
            view["value"].set_text("Off")
            view["pill"].set_text("Off")
        elif pct is None:
            view["value"].set_text("n/a")
            view["pill"].set_text("No reading")
        else:
            view["value"].set_text(f"{pct:.1f} %")
            view["pill"].set_text(f"{_fmt_mib(vram['used'])} / {_fmt_mib(vram['total'])}")
        view["summary"].set_text(subwin_summary_text(history.summary("vram"), "{:.0f}", "%"))
        view["spark"].set_series(history.series("vram"), subwin_color("vram"))

        mclk = vram.get("mem_clk_cur") if vram else None
        mclk_max = vram.get("mem_clk_max") if vram else None
        self._update_clock_card(view, "vram", "vram_clk", mclk, mclk_max, state, history)

        rows = []
        if vram:
            rows.append(("GPU", vram.get("name") or "Discrete GPU"))
            if gpus.get("mode"):
                rows.append(("Active mode", _GPU_MODE_WORDS.get(gpus["mode"], gpus["mode"])))
            if vram.get("driver"):
                rows.append(("Driver", vram["driver"]))
            if vram.get("runtime"):
                rt = "Suspended (D3cold)" if vram["runtime"] == "suspended" else vram["runtime"]
                rows.append(("Power state", rt))
            if state == "ok":
                if vram.get("used") is not None and vram.get("total") is not None:
                    rows.append(("Used / Total", f"{_fmt_mib(vram['used'])} / {_fmt_mib(vram['total'])}"))
                if vram.get("free") is not None:
                    rows.append(("Free", _fmt_mib(vram["free"])))
                if vram.get("mem_load") is not None:
                    rows.append(("Memory controller load", f"{vram['mem_load']:.0f} %"))
                if mclk is not None:
                    m_line = _fmt_mhz(mclk)
                    if mclk_max is not None:
                        m_line += f"  /  {mclk_max:.0f} MHz max"
                    rows.append(("Memory clock", m_line))
                if vram.get("clk_cur") is not None:
                    c_line = _fmt_mhz(vram["clk_cur"])
                    if vram.get("clk_max") is not None:
                        c_line += f"  /  {vram['clk_max']:.0f} MHz max"
                    rows.append(("Core clock", c_line))
        subwin_fill_grid(self, view["info_grid"], rows)
        self._update_gpu_procs(view, vram, state)
