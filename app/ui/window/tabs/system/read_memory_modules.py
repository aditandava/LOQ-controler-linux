class SystemReadMixin:
    def read_memory_modules(self):
        def done(result, error):
            self.set_busy(False)
            if error:
                self.say(error, True)
                return
            self.sys_extra["modules"] = ("Memory", result)
            self.render_system()
            if getattr(self, "last_data", None) is not None and hasattr(self, "update_subwindows"):
                self.update_subwindows(self.last_data)
            self.say("Memory modules read")

        if self.busy:
            return
        self.set_busy(True)
        self.background(memory_modules, done)

    def read_nvidia_memory(self):
        def done(result, error):
            self.set_busy(False)
            if error:
                self.say(error, True)
                return
            self.sys_extra["nvidia"] = ("Graphics", result)
            self.render_system()
            self.say("NVIDIA memory read")

        if self.busy:
            return
        if nvidia_state() == "off":
            self.say("The NVIDIA GPU is switched off")
            return
        self.set_busy(True)
        self.background(nvidia_memory, done)
