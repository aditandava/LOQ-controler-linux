# -------------------------------------------------- Dashboard sub-window: battery power

class SubPowerMixin:
    """Battery Power sub-window builder and live updater."""

    def build_sub_power(self, body):
        hero = self.subwin_hero_card(body, "watts", None, " W")
        drain_card = self.card(body, "Power drain breakdown")
        drain_grid = self.subwin_grid(drain_card)
        rate_card = self.card(body, "Screen refresh rate")
        rate_row = Choice(self, lambda r: self.act(lambda: set_refresh(r)))
        self.add(rate_card, rate_row.box)
        preset_card = self.card(body, "Quick power presets")
        preset_row = WrapChoice(self, lambda k: self.act(lambda: apply_preset(k)), columns=2)
        self.add(preset_card, preset_row.box)
        return {
            **hero,
            "drain_grid": drain_grid,
            "rate_card": rate_card,
            "rate_row": rate_row,
            "preset_card": preset_card,
            "preset_row": preset_row,
        }

    def update_sub_power(self, view, data, history):
        bat = data.get("battery")
        watts = bat.get("watts") if bat else None
        status = bat.get("status") if bat else None
        view["value"].set_text("n/a" if watts is None else f"{watts:.1f} W")
        view["pill"].set_text(status or "No reading")
        view["summary"].set_text(subwin_summary_text(history.summary("watts"), "{:.1f}", " W"))
        view["spark"].set_series(history.series("watts"), subwin_color("watts"))

        detail = (data.get("details") or {}).get("watts") or {}
        cpu_w = detail.get("cpu_watts")
        nvidia_map = {"active": "Awake (drawing power)", "suspended": "Sleeping (D3cold)",
                      "off": "Off / not detected"}
        nv_state = data.get("nvidia")
        rows = [("Battery rate", f"{watts:.1f} W ({status})" if watts is not None else "n/a")]
        if bat and bat.get("hours") is not None:
            est = hours_text(bat["hours"])
            if est:
                rows.append(("Estimated time", est))
        rows.append(("CPU package power", f"{cpu_w:.1f} W" if cpu_w is not None else "Unavailable (kernel restricted)"))
        rows.append(("NVIDIA GPU", nvidia_map.get(nv_state, str(nv_state))))
        screen = data.get("display")
        light = data.get("backlight")
        if screen or light:
            scr_parts = []
            if screen and screen.get("active"):
                scr_parts.append(f"{screen['active']} Hz")
            if light and light.get("max"):
                pct = round(light["value"] * 100 / light["max"])
                scr_parts.append(f"{pct}% brightness")
            rows.append(("Display", " · ".join(scr_parts) or "n/a"))
        kb = data.get("keyboard")
        if kb:
            rows.append(("Keyboard backlight", "Off" if kb["value"] == 0 else f"Level {kb['value']} / {kb['max']}"))
        subwin_fill_grid(self, view["drain_grid"], rows)

        self.visible(view["rate_card"], bool(screen and screen.get("options")))
        if screen and screen.get("options"):
            view["rate_row"].update([(r, f"{r} Hz") for r in screen["options"]], screen["active"])

        unplugged = data.get("ac") is False
        preset_opts = [(k, p[0]) for k, p in PRESETS.items() if not (unplugged and k == "boost")]
        view["preset_row"].update(preset_opts, None)
