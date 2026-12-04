class ShowGpuCardsMixin:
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
