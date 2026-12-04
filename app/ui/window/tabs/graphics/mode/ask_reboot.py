class GpuRebootMixin:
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
