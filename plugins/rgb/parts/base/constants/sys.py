SYS = Path("/sys")


ITE_RULES = Path("/etc/udev/rules.d/70-ite-kbd.rules")


ITE_VENDOR = 0x048D


ITE_PIDS = [0xC995, 0xC994, 0xC993, 0xC985, 0xC984, 0xC983,
            0xC975, 0xC973, 0xC965, 0xC963, 0xC955]


ZONE_NAMES = ["Zone 1", "Zone 2", "Zone 3", "Zone 4"]


EFFECTS = ["Static", "Breath", "Wave", "Smooth Spectrum", "Off"]


EFFECT_OPTS = [("Static", "Static"), ("Breath", "Breath"), ("Wave", "Wave"),
               ("Smooth Spectrum", "Spectrum"), ("Off", "Off")]


EFFECT_CODES = {"Static": 0x01, "Breath": 0x03, "Wave": 0x04,
                "Smooth Spectrum": 0x06, "Off": 0x01}


BRIGHTNESS_OPTS = [(1, "Low"), (2, "High")]


