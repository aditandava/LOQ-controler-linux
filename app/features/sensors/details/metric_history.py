# -------------------------------------------------- Dashboard sub-window rolling history

MAX_HISTORY = 120  # samples (~2 minutes at the Dashboard's 1 s refresh)


class MetricHistory:
    """Rolling sample history and session min/avg/max per dashboard metric."""

    def __init__(self, limit=MAX_HISTORY):
        self.limit = limit
        self.samples = {}
        self.stats = {}  # key -> [min, sum, count, max]

    def push(self, key, value):
        if value is None:
            return
        value = float(value)
        series = self.samples.setdefault(key, [])
        series.append(value)
        if len(series) > self.limit:
            del series[:len(series) - self.limit]
        stat = self.stats.get(key)
        if stat is None:
            self.stats[key] = [value, value, 1, value]
        else:
            stat[0] = min(stat[0], value)
            stat[1] += value
            stat[2] += 1
            stat[3] = max(stat[3], value)

    def count(self, key):
        """How many readings have been pushed for `key`: grows by one with every new reading."""
        stat = self.stats.get(key)
        return stat[2] if stat else 0

    def series(self, key):
        return list(self.samples.get(key, ()))

    def summary(self, key):
        """Returns (current, min, avg, max) or None if no samples yet."""
        series = self.samples.get(key)
        stat = self.stats.get(key)
        if not series or not stat:
            return None
        return series[-1], stat[0], stat[1] / stat[2], stat[3]
