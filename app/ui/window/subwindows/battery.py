# -------------------------------------------------- Dashboard sub-window: battery

class SubBatteryMixin:
    """Battery sub-window builder and live updater."""

    def build_sub_battery(self, body):
        hero = self.subwin_hero_card(body, "battery", (0, 100), "%")
        info_card = self.card(body, "Health & hardware")
        info_grid = self.subwin_grid(info_card)
        charge_card = self.card(body, "Battery charging")
        charge_row = Choice(self, lambda v: self.act(lambda: set_charge(v)))
        self.add(charge_card, charge_row.box)
        charge_note = self.add(charge_card, self.label("", "muted"))
        idle_card = self.card(body, "Sleep & idle timer (hypridle)")
        idle_row = Choice(self, lambda v: self.act(lambda: set_idle(v)))
        self.add(idle_card, idle_row.box)
        idle_note = self.add(idle_card, self.label("", "muted"))
        return {
            **hero,
            "info_grid": info_grid,
            "charge_card": charge_card,
            "charge_row": charge_row,
            "charge_note": charge_note,
            "idle_card": idle_card,
            "idle_row": idle_row,
            "idle_note": idle_note,
        }

    def update_sub_battery(self, view, data, history):
        bat = data.get("battery")
        cap = bat.get("capacity") if bat else None
        view["value"].set_text("n/a" if cap is None else f"{cap}%")
        view["pill"].set_text(battery_words(bat) if bat else "No battery")
        view["summary"].set_text(subwin_summary_text(history.summary("battery"), "{:.0f}", "%"))
        view["spark"].set_series(history.series("battery"), subwin_color("battery", cap))

        detail = (data.get("details") or {}).get("battery")
        rows = []
        if bat:
            rows.append(("Status", bat["status"]))
            if bat["status"] == "Charging":
                approx = "~" if bat.get("stop_approx") else ""
                rows.append(("Charge limit", f"{approx}{bat['stop']}%"))
            if bat.get("health") is not None:
                rows.append(("Battery health", f"{bat['health']:.1f}%"))
            if bat.get("cycles") is not None:
                rows.append(("Charge cycles", str(bat["cycles"])))
        if detail:
            if detail.get("energy_now") is not None:
                rows.append(("Current energy", f"{detail['energy_now']:.1f} Wh"))
            if detail.get("energy_full") is not None and detail.get("energy_design") is not None:
                rows.append(("Full / design capacity",
                             f"{detail['energy_full']:.1f} / {detail['energy_design']:.1f} Wh"))
            if detail.get("voltage") is not None:
                rows.append(("Voltage", f"{detail['voltage']:.2f} V"))
            if detail.get("temp") is not None:
                rows.append(("Battery temperature", f"{detail['temp']:.1f} °C"))
            hw_name = " ".join(p for p in (detail.get("manufacturer"), detail.get("model"),
                                          detail.get("technology")) if p)
            if hw_name:
                rows.append(("Hardware", hw_name))
        subwin_fill_grid(self, view["info_grid"], rows)

        charge = data.get("charge")
        if charge:
            view["charge_row"].update([(c, CHARGE_LABELS[c]) for c in charge["options"]], charge["active"])
            view["charge_note"].set_text(charge_note(charge, bat, data.get("ac")))
        else:
            view["charge_row"].update([], None)
            view["charge_note"].set_text("Not available. Check that ideapad_laptop is loaded.")

        idle = data.get("idle")
        self.visible(view["idle_card"], idle is not None)
        if idle:
            view["idle_row"].update([(k, v[0]) for k, v in IDLE_PRESETS.items()], idle["active"])
            view["idle_note"].set_text(idle["note"])
