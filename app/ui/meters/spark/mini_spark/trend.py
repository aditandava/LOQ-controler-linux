class MiniSparkMathMixin:
    def trend(self):
        """(arrow, change) of the newest reading against ten readings ago, or None."""
        if len(self.values) < 4:
            return None
        change = self.values[-1] - self.values[max(0, len(self.values) - 11)]
        decimals = SPARK_DECIMALS.get(self.key, 0)
        if round(abs(change), decimals) == 0:
            return "▬", 0.0
        return ("▲" if change > 0 else "▼"), change

    def bounds(self, shown):
        low, high = min(shown), max(shown)
        span = max(SPARK_MIN_SPAN.get(self.key, SPARK_SPAN_DEFAULT), (high - low) * 1.2)
        middle = (low + high) / 2
        low = middle - span / 2
        if self.key != "cpu_temp" and low < 0:  # loads, memory and watts do not go below zero
            low = 0.0
        return low, low + span
