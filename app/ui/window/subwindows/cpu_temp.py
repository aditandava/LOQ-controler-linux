# -------------------------------------------------- Dashboard sub-window: CPU temperature

class SubCpuTempMixin:
    """CPU Temperature sub-window builder and live updater."""

    def build_sub_cpu_temp(self, body):
        hero = self.subwin_hero_card(body, "cpu_temp", (30, 100), "°C")
        fans_card = self.card(body, "Cooling & fans")
        fans_grid = self.subwin_grid(fans_card)
        sensors_card = self.card(body, "Thermal sensors")
        sensors_grid = self.subwin_grid(sensors_card)
        action_card = self.card(body, "Cooling & performance mode")
        profile_row = WrapChoice(self, lambda v: self.act(lambda: set_profile(v)))
        self.add(action_card, profile_row.box)
        return {
            **hero,
            "fans_grid": fans_grid,
            "sensors_grid": sensors_grid,
            "action_card": action_card,
            "profile_row": profile_row,
        }

    def update_sub_cpu_temp(self, view, data, history):
        temp = data.get("cpu_temp")
        view["value"].set_text("n/a" if temp is None else f"{temp:.1f} °C")
        view["pill"].set_text(temp_word(temp))
        view["summary"].set_text(subwin_summary_text(history.summary("cpu_temp"), "{:.0f}", " °C"))
        view["spark"].set_series(history.series("cpu_temp"), subwin_color("cpu_temp", temp))

        fans = data.get("fans") or []
        state, gpu = data.get("gpu_temp") or ("none", None)
        gpu_words = {"sleep": "Sleeping", "off": "Off"}
        fan_rows = []
        if len(fans) == 1:
            fan_rows.append(("Fan speed", f"{fans[0]} RPM"))
        else:
            fan_rows.append(("CPU fan", f"{fans[0]} RPM" if len(fans) > 0 else "n/a"))
            fan_rows.append(("GPU fan", f"{fans[1]} RPM" if len(fans) > 1 else "n/a"))
        fan_rows.append(("GPU temperature", f"{gpu:.0f} °C" if state == "ok" else gpu_words.get(state, "n/a")))
        subwin_fill_grid(self, view["fans_grid"], fan_rows)

        sensors = (data.get("details") or {}).get("cpu_temp")
        if sensors is None:
            sensor_rows = [("Sensors", "Reading…")]
        else:
            sensor_rows = []
            for item in sensors:
                extra = f" (crit {item['crit']:.0f}°C)" if item.get("crit") else ""
                sensor_rows.append((f"{item['chip']} · {item['label']}", f"{item['temp']:.1f} °C{extra}"))
        subwin_fill_grid(self, view["sensors_grid"], sensor_rows)

        profile = data.get("profile")
        self.visible(view["action_card"], profile is not None)
        if profile:
            source = "battery" if data.get("ac") is False else "ac"
            usable = usable_profiles(profile["options"], source)
            view["profile_row"].update([(p, PROFILE_LABELS.get(p, p)) for p in usable],
                                         profile["active"], PROFILE_HELP)
