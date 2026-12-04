class SubGpuBuildMixin:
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
