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

    def show_source(self, data):
        battery = data["battery"]
        source = {True: "On charger", False: "On battery", None: "Power source unknown"}[data["ac"]]
        status = f" · {battery['status']}" if battery else ""
        self.subtitle.set_text(source + status)


