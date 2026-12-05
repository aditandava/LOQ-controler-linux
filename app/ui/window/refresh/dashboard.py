class ShowDashboardMixin:
    """Fills the dashboard and the title row."""

    def show_stats(self, data):
        temp, use, memory, battery = (data[k] for k in ("cpu_temp", "cpu_use", "memory", "battery"))
        history = getattr(self, "metric_history", None)
        if history is not None:
            history.push("cpu_temp", temp)
            history.push("cpu_use", use)
            history.push("memory", (memory[0] / memory[1] * 100.0) if memory else None)
            history.push("battery", battery.get("capacity") if battery else None)
            history.push("watts", battery.get("watts") if battery else None)
        self.stat("cpu_temp", "n/a" if temp is None else f"{temp:.0f}", "" if temp is None else "°C",
                  None if temp is None else temp_level(temp), pill=temp_word(temp))
        self.stat("cpu_use", "…" if use is None else f"{use:.0f}", "" if use is None else "%",
                  None if use is None else use / 100, pill=load_word(use))
        if memory:
            used, total = memory
            self.stat("memory", f"{used / total * 100:.0f}", "%", used / total,
                      pill=f"{used:.1f} / {total:.1f} GiB")
        else:
            self.stat("memory", "n/a", pill="No reading")
        status = battery["status"] if battery else None
        if battery and battery["capacity"] is not None:
            self.stat("battery", f"{battery['capacity']}", "%", battery["capacity"] / 100,
                      charging=status == "Charging", pill=battery_words(battery))
        else:
            self.stat("battery", "n/a", pill="No battery")
        watts = battery["watts"] if battery else None
        self.stat("watts", "n/a" if watts is None else f"{watts:.1f}", "" if watts is None else "W",
                  None if watts is None else power_level(watts),
                  charging=status == "Charging", pill=status or "No reading")
        self.show_gpu_cards(data.get("gpus"), history)

    def show_gpu_cards(self, gpus, history):
        if not gpus:
            return
        if hasattr(self, "apply_gpu_layout"):
            self.apply_gpu_layout(gpus.get("mode"))
        igpu = gpus.get("igpu")
        dgpu = gpus.get("dgpu")
        vram = gpus.get("vram")
        if history is not None:
            history.push("igpu", igpu.get("load") if igpu else None)
            history.push("igpu_clk", igpu.get("clk_cur") if igpu else None)
            history.push("dgpu", dgpu.get("load") if dgpu else None)
            history.push("dgpu_clk", dgpu.get("clk_cur") if dgpu else None)
            history.push("vram", vram.get("pct") if vram else None)
            history.push("vram_clk", vram.get("mem_clk_cur") if vram else None)
        for key, info in (("igpu", igpu), ("dgpu", dgpu)):
            if key not in self.stats:
                continue
            state = info.get("state") if info else "off"
            load = info.get("load") if info else None
            if state == "sleep":
                self.stat(key, "Sleep", pill="Sleeping")
            elif state == "off":
                self.stat(key, "Off", pill="Off")
            elif load is None:
                msg = "Measuring" if key == "igpu" and info and info.get("driver") in ("i915", "xe") else "No reading"
                self.stat(key, "n/a", pill=msg)
            else:
                clk = info.get("clk_cur")
                pill = f"{clk:.0f} MHz" if clk is not None else load_word(load)
                self.stat(key, f"{load:.0f}", "%", load / 100.0, pill=pill)
        if "vram" in self.stats:
            vstate = vram.get("state") if vram else "off"
            pct = vram.get("pct") if vram else None
            if vstate == "sleep":
                self.stat("vram", "Sleep", pill="Sleeping")
            elif vstate == "off":
                self.stat("vram", "Off", pill="Off")
            elif pct is None:
                self.stat("vram", "n/a", pill="No reading")
            else:
                used, total = vram["used"], vram["total"]
                pill = (f"{used / 1024:.1f} / {total / 1024:.1f} GiB"
                        if total >= 1024 else f"{used:.0f} / {total:.0f} MiB")
                self.stat("vram", f"{pct:.0f}", "%", pct / 100.0, pill=pill)

    def show_source(self, data):
        battery = data["battery"]
        source = {True: "On charger", False: "On battery", None: "Power source unknown"}[data["ac"]]
        status = f" · {battery['status']}" if battery else ""
        self.subtitle.set_text(source + status)


