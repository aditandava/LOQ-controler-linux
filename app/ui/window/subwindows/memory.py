# -------------------------------------------------- Dashboard sub-window: memory

class SubMemoryMixin:
    """Memory sub-window builder and live updater."""

    def build_sub_memory(self, body):
        hero = self.subwin_hero_card(body, "memory", (0, 100), "%")
        mem_card = self.card(body, "Memory breakdown")
        mem_grid = self.subwin_grid(mem_card)
        procs_card = self.card(body, "Top memory processes")
        procs_grid = self.subwin_grid(procs_card)
        hw_card = self.card(body, "Hardware modules")
        hw_note = self.add(hw_card, self.label("Inspect physical RAM sticks & speeds (asks for password).", "muted"))
        hw_btn = self.add(hw_card, self.button("Read memory modules", self.read_memory_modules))
        return {
            **hero,
            "mem_grid": mem_grid,
            "procs_grid": procs_grid,
            "hw_note": hw_note,
            "hw_btn": hw_btn,
        }

    def update_sub_memory(self, view, data, history):
        mem = data.get("memory")
        if mem:
            used, total = mem
            pct = used / total * 100.0
            view["value"].set_text(f"{pct:.1f} %")
            view["pill"].set_text(f"{used:.1f} / {total:.1f} GiB")
        else:
            view["value"].set_text("n/a")
            view["pill"].set_text("No reading")
        view["summary"].set_text(subwin_summary_text(history.summary("memory"), "{:.0f}", "%"))
        view["spark"].set_series(history.series("memory"), subwin_color("memory"))

        detail = (data.get("details") or {}).get("memory")
        if detail is None:
            subwin_fill_grid(self, view["mem_grid"], [("Status", "Reading…")])
            subwin_fill_grid(self, view["procs_grid"], [("Processes", "Reading…")])
        else:
            swap_note = " (ZRAM)" if detail["zram"] else ""
            rows = [
                ("Used (apps & active)", f"{detail['used']:.2f} GiB"),
                ("Available", f"{detail['available']:.2f} GiB"),
                ("Page cache & reclaimable", f"{detail['cached']:.2f} GiB"),
                ("Buffers / Kernel slab", f"{detail['buffers']:.2f} / {detail['slab']:.2f} GiB"),
                ("Free (unallocated)", f"{detail['free']:.2f} GiB"),
                (f"Swap{swap_note}",
                 f"{detail['swap_used']:.2f} / {detail['swap_total']:.2f} GiB"
                 if detail["swap_total"] > 0 else "Disabled"),
            ]
            subwin_fill_grid(self, view["mem_grid"], rows)
            procs = detail.get("processes") or []
            proc_rows = [(f"{p['name']} (PID {p['pid']})",
                          f"{p['mib'] / 1024:.2f} GiB" if p["mib"] >= 1024 else f"{p['mib']:.0f} MiB")
                         for p in procs]
            subwin_fill_grid(self, view["procs_grid"], proc_rows)

        modules = self.sys_extra.get("modules")
        if modules:
            view["hw_note"].set_text("\n".join(f"{k.strip()}: {v}" for k, v in modules[1]))
