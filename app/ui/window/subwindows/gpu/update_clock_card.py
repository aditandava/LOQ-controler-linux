class SubGpuCardsMixin:
    def _update_clock_card(self, view, key, clk_key, clk_cur, clk_max, state, history):
        color = subwin_color(key)
        if state == "sleep":
            view["clk_val"].set_text("Sleep")
            view["clk_pill"].set_text("Sleeping")
        elif state == "off":
            view["clk_val"].set_text("Off")
            view["clk_pill"].set_text("Off")
        elif clk_cur is None:
            view["clk_val"].set_text("n/a")
            view["clk_pill"].set_text(f"Max {clk_max:.0f} MHz" if clk_max is not None else "No reading")
        else:
            view["clk_val"].set_text(f"{clk_cur:.0f} MHz")
            view["clk_pill"].set_text(f"Max {clk_max:.0f} MHz" if clk_max is not None else "Active")
        view["clk_summary"].set_text(subwin_summary_text(history.summary(clk_key), "{:.0f}", " MHz"))
        view["clk_spark"].set_series(history.series(clk_key), color)

    def _update_gpu_procs(self, view, info, state):
        if "procs_grid" not in view:
            return
        if state == "sleep":
            rows = [("Status", "Sleeping (D3cold) — idle to save power")]
        elif state == "off":
            rows = [("Status", "Switched off")]
        else:
            procs = (info or {}).get("processes")
            if procs is None:
                rows = [("Status", "No per-process data")]
            elif not procs:
                rows = [("Status", "No active GPU processes")]
            else:
                rows = [(f"{p['name']} (PID {p['pid']} · {p['kind']})", _fmt_mib(p["mib"])) for p in procs]
        subwin_fill_grid(self, view["procs_grid"], rows)
