class GpuModeMixin:
    """Graphics tab: GPU / MUX mode."""

    def ask_gpu(self, mode):
        if self.busy or self.gpu_current is None:
            return
        shown = graphics_state(self.gpu_current)
        kind, message = gpu_action(mode, shown)
        if kind in ("none", "blocked"):
            self.say(message, kind == "blocked")
            return
        if kind == "mux":
            title = f"Switch screen to {GPU_LABELS[mode]}?"
            body = "This changes a firmware setting. It takes effect after a reboot."
            if mode == "dgpu":
                warn = '<span foreground="#d97706"><b>⚠️ WARNING:</b></span>'
                if on_ac() is False:
                    body = (f"{warn} You are on battery. dGPU only drains it quickly, "
                            "so plug in the charger if you can.\n\n" + body)
                body += ("\n\nBattery life will be much shorter.\n\n"
                         "If the screen stays black after reboot: restart, "
                         "press F2, and set Graphics Device back to the switchable option.")
                if os.environ.get("AQ_DRM_DEVICES"):
                    body += (f"\n\n{warn} AQ_DRM_DEVICES is set in your Hyprland config. "
                             "Remove it first, or the desktop may not start.")
            if mode == "hybrid" and shown.get("config") == "nvidia":
                body += ("\n\nYour envycontrol setting is still dGPU only, so its driver settings "
                         "are put back as well. That rebuilds the boot image and can take a few "
                         "minutes. Do not power off until it finishes.")
            work, wait = (lambda: set_mux(mode)), "Asking the firmware…"
        elif kind == "envy_dgpu":
            warn = '<span foreground="#d97706"><b>⚠️ WARNING:</b></span>'
            title = "Switch GPU to dGPU only?"
            body = ("Save your work first. This laptop has no firmware screen switch, so NVIDIA is "
                    "made the main GPU with envycontrol. It rewrites driver settings and rebuilds "
                    "the boot image, which can take a few minutes. Do not power off until it "
                    "finishes.\n\nBattery life will be much shorter.\n\n"
                    "If the screen stays black after reboot, press Ctrl+Alt+F3, log in and run:\n"
                    "sudo envycontrol -s hybrid &amp;&amp; sudo reboot")
            if on_ac() is False:
                body = f"{warn} You are on battery. dGPU only drains it quickly.\n\n" + body
            if os.environ.get("WAYLAND_DISPLAY"):
                body = (f"{warn} You are on Wayland (for example Hyprland). envycontrol keeps "
                        "Wayland in hybrid mode, so the desktop may not move to NVIDIA.\n\n"
                        + body)
            if os.environ.get("AQ_DRM_DEVICES"):
                body += (f"\n\n{warn} AQ_DRM_DEVICES is set in your Hyprland config. "
                         "Remove it first, or the desktop may not start.")
            work, wait = set_envy_dgpu, "Switching GPU mode. Please wait…"
        elif kind == "igpu":
            title = f"Switch GPU to {GPU_LABELS[mode]}?"
            body = ("Save your work first. This changes a firmware setting and takes effect "
                    "after a reboot.\n\n"
                    "If the screen stays black after reboot, press Ctrl+Alt+F3, log in and run:\n"
                    "sudo /usr/local/libexec/loq-center-helper gpu hybrid && sudo reboot")
            if mode == "integrated":
                body += "\n\nExternal screens on NVIDIA-wired ports (often HDMI) will stop working."
                if os.environ.get("AQ_DRM_DEVICES"):
                    body += ("\n\nAQ_DRM_DEVICES is set in your Hyprland config. If it names the "
                             "NVIDIA card, remove it first, or the desktop may not start.")
            work, wait = (lambda: set_gpu(mode)), "Asking the firmware…"
        else:
            title = f"Switch GPU to {GPU_LABELS[mode]}?"
            body = ("Save your work first. This rewrites driver settings and rebuilds the boot "
                    "image, which can take a few minutes. Do not power off until it finishes.\n\n"
                    "If the screen stays black after reboot, press Ctrl+Alt+F3, log in and run:\n"
                    "sudo envycontrol -s hybrid && sudo reboot")
            if mode == "integrated":
                body += "\n\nExternal screens on NVIDIA-wired ports (often HDMI) will stop working."
            work, wait = (lambda: set_gpu(mode)), "Switching GPU mode. Please wait…"
        if not self.confirm(title, body, markup=mode == "dgpu"):
            return

        def after(error):
            self.refresh_gpu_mode()
            if not error:
                self.reboot.set_no_show_all(False)
                self.reboot.show_all()

        self.act(work, wait, after)

    def ask_reboot(self):
        if self.confirm("Reboot now?", "Unsaved work will be lost."):
            def reboot():
                code, _, err = run(["systemctl", "reboot"])
                if code != 0:
                    raise ActionError(err or "Reboot failed.")
                return "Rebooting…"
            self.act(reboot)

    def refresh_gpu_mode(self):
        def done(state, error):
            self.gpu_current = state
            if error:
                self.mode_label.set_text(error)
                return
            if state.get("unsupported"):
                self.mode_label.set_text(state["unsupported"])
                self.mode_row.update([], None)
                return
            can_integrate = (state["config"] is not None or state.get("igpu")
                             or nvidia_missing(state))
            options = [(name, label) for name, label in GPU_LABELS.items()
                       if (name != "integrated" or can_integrate)
                       and (name != "dgpu" or not no_dgpu_route(state))]
            waiting = state["pending"] or state.get("igpu_pending")
            if waiting:
                text = f"{GPU_LABELS[waiting]} selected. Reboot to apply."
            elif nvidia_missing(state):
                text = f"Running now: Integrated. {NVIDIA_MISSING_HINT}"
            elif state["dgpu"]:
                text = "Running now: dGPU only (the screen is on NVIDIA)."
            elif state.get("igpu") == "integrated":
                text = ("Integrated is set in the firmware, but NVIDIA is still on. Reboot, or "
                        "check: journalctl -b -u loq-center-igpu"
                        if state["present"] else "Running now: Integrated (NVIDIA is off).")
            elif state["config"] is None and state.get("igpu"):
                text = "Running now: Hybrid."
            elif state["config"] is None:
                text = "Integrated mode needs the optional tool envycontrol (not installed)."
            elif state["config"] == "nvidia":
                text = "Configured mode: dGPU only (envycontrol)"
            else:
                text = f"Configured mode: {state['config']}"
            self.mode_label.set_text(text)
            self.mode_row.update(options, selected_gpu(state))

        self.background(graphics_state, done)


