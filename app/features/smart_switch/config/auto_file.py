# --------------------------------------------- settings per power source (auto switch)

AUTO_FILE = CONFIG_DIR / "loq-center" / "auto.json"


AUTO_SOURCES = {"ac": "On charger", "battery": "On battery"}


SWITCH_NAME = "Smart Switch"  # the tab that changes settings with the charger


SWITCH_HINTS = {"ac": "Applied when plugged in", "battery": "Applied when unplugged"}


AUTO_KEYS = ("profile", "refresh", "idle", "brightness")


AUTO_TITLES = {"profile": "Performance", "refresh": "Refresh rate", "idle": "Sleep after",
               "brightness": "Brightness"}


AUTO_BRIGHTNESS = (20, 30, 40, 50, 60, 70, 80, 90, 100)


def _is_int(value):
    return isinstance(value, int) and not isinstance(value, bool)


