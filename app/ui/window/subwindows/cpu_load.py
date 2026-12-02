# -------------------------------------------------- Dashboard sub-window: CPU load

class SubCpuLoadMixin:
    """CPU Load sub-window builder and live updater."""

    def build_sub_cpu_load(self, body):
        hero = self.subwin_hero_card(body, "cpu_use", (0, 100), "%")
        exec_card = self.card(body, "Clocks & load")
        exec_grid = self.subwin_grid(exec_card)
        cores_card = self.card(body, "Per-core usage")
        core_bars = CoreBarsWidget(self)
        self.add(cores_card, core_bars.area)
        procs_card = self.card(body, "Top CPU processes")
        procs_grid = self.subwin_grid(procs_card)
        action_card = self.card(body, "Performance mode")
        profile_row = WrapChoice(self, lambda v: self.act(lambda: set_profile(v)))
        self.add(action_card, profile_row.box)
        return {
            **hero,
            "exec_grid": exec_grid,
            "core_bars": core_bars,
            "procs_grid": procs_grid,
            "action_card": action_card,
            "profile_row": profile_row,
        }

    def update_sub_cpu_load(self, view, data, history):
        use = data.get("cpu_use")
        view["value"].set_text("…" if use is None else f"{use:.1f} %")
        view["pill"].set_text(load_word(use))
        view["summary"].set_text(subwin_summary_text(history.summary("cpu_use"), "{:.0f}", "%"))
        view["spark"].set_series(history.series("cpu_use"), subwin_color("cpu_use"))

        detail = (data.get("details") or {}).get("cpu_use")
        if detail is None:
            subwin_fill_grid(self, view["exec_grid"], [("Status", "Reading…")])
            subwin_fill_grid(self, view["procs_grid"], [("Processes", "Sampling…")])
        else:
            exec_rows = []
            if detail.get("load_avg"):
                exec_rows.append(("Load avg (1m / 5m / 15m)", "  /  ".join(detail["load_avg"])))
            if detail.get("avg_mhz") is not None:
                exec_rows.append(("Clock (avg / max)",
                                  f"{detail['avg_mhz'] / 1000:.2f} / {detail['max_mhz'] / 1000:.2f} GHz"))
            if detail.get("breakdown"):
                bd = detail["breakdown"]
                exec_rows.append(("CPU time split",
                                  f"User {bd['user']:.1f}% · Sys {bd['system']:.1f}% · I/O {bd['iowait']:.1f}%"))
            if detail.get("governor"):
                exec_rows.append(("Governor", detail["governor"]))
            if detail.get("boost") is not None:
                exec_rows.append(("CPU turbo / boost", "Enabled" if detail["boost"] else "Disabled"))
            subwin_fill_grid(self, view["exec_grid"], exec_rows)
            view["core_bars"].set_cores(detail.get("cores"))
            procs = detail.get("processes") or []
            proc_rows = [(f"{p['name']} (PID {p['pid']})", f"{p['pct']:.1f}%") for p in procs]
            subwin_fill_grid(self, view["procs_grid"], proc_rows or [("Processes", "Idle (< 0.1%)")])

        profile = data.get("profile")
        self.visible(view["action_card"], profile is not None)
        if profile:
            source = "battery" if data.get("ac") is False else "ac"
            usable = usable_profiles(profile["options"], source)
            view["profile_row"].update([(p, PROFILE_LABELS.get(p, p)) for p in usable],
                                         profile["active"], PROFILE_HELP)
