class FanWatcher:
    """Fan RPM through the root helper (acpi_call). One helper process serves the whole session."""

    def __init__(self):
        self.process = None
        self.latest, self.stamp = [], 0.0

    def speeds(self):
        if self.process is None:
            if not os.path.exists(HELPER):
                return []
            try:
                self.process = subprocess.Popen(
                    ["pkexec", HELPER, "watch", "fans"], stdin=subprocess.DEVNULL,
                    stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True)
            except OSError:
                return []
            threading.Thread(target=self._listen, daemon=True).start()
        # An old reading is worse than none
        return self.latest if time.monotonic() - self.stamp < 7 else []

    def _listen(self):
        for line in self.process.stdout:
            try:
                values = json.loads(line)
            except ValueError:
                continue
            if isinstance(values, list) and all(isinstance(v, int) for v in values):
                self.latest, self.stamp = values, time.monotonic()
        self.process.wait()  # never restarted, so a refusal cannot cause repeated prompts


