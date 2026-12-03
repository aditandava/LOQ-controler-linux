# -------------------------------------------------- Dashboard sub-windows: iGPU, dGPU, VRAM

_GPU_MODE_WORDS = {"igpu": "Integrated", "hybrid": "Hybrid", "dgpu": "dGPU only"}


def _fmt_mhz(val):
    return "n/a" if val is None else f"{val:.0f} MHz"


def _fmt_mib(mib):
    if mib is None:
        return "n/a"
    return f"{mib / 1024:.2f} GiB" if mib >= 1024 else f"{mib:.0f} MiB"


class SubGpuMixin:
    """iGPU, dGPU, and VRAM sub-window builders and live updaters."""

    def _build_gpu_subwin(self, body, key, clock_title, detail_title, with_procs=False):
        hero = self.subwin_hero_card(body, key, (0, 100), "%")
        clk_card = self.card(body, clock_title)
        top = self.Gtk.Box(spacing=8)
        clk_val = self.label("…", "value")
        clk_pill = self.label("…", "pill")
        clk_pill.set_valign(self.Gtk.Align.CENTER)
        top.pack_start(clk_val, True, True, 0)
        top.pack_end(clk_pill, False, False, 0)
        self.add(clk_card, top)
        clk_summary = self.add(clk_card, self.label("Min —  ·  Avg —  ·  Max —", "muted"))
        clk_spark = SparklineWidget(self, subwin_color(key), fixed_range=None, unit=" MHz")
        self.add(clk_card, clk_spark.area)
        info_card = self.card(body, detail_title)
        info_grid = self.subwin_grid(info_card)
        view = {
            **hero,
            "clk_val": clk_val,
            "clk_pill": clk_pill,
            "clk_summary": clk_summary,
            "clk_spark": clk_spark,
            "info_grid": info_grid,
        }
        if with_procs:
            procs_card = self.card(body, "Active GPU processes")
            view["procs_grid"] = self.subwin_grid(procs_card)
        return view

    def build_sub_igpu(self, body):
        return self._build_gpu_subwin(body, "igpu", "Core clock speed", "Integrated GPU details")

    def build_sub_dgpu(self, body):
        return self._build_gpu_subwin(body, "dgpu", "Core clock speed", "Discrete GPU details", with_procs=True)

    def build_sub_vram(self, body):
        return self._build_gpu_subwin(body, "vram", "Memory clock speed", "VRAM & clock details", with_procs=True)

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

    def update_sub_igpu(self, view, data, history):
        gpus = data.get("gpus") or {}
        self._update_gpu_compute(view, "igpu", gpus.get("igpu"), gpus.get("mode"), history)

    def update_sub_dgpu(self, view, data, history):
        gpus = data.get("gpus") or {}
        self._update_gpu_compute(view, "dgpu", gpus.get("dgpu"), gpus.get("mode"), history)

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
