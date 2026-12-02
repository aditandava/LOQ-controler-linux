# ----------------------------------------------------------------------- presets

# key: (title, performance modes to try in order, refresh pick, brightness %, extras)
PRESETS = {
    "ultra": ("Ultra saver", ["ultra-saver"], min, 20, {"keyboard": 0, "idle": 5}),
    "saver": ("Battery saver", ["low-power", "quiet"], min, 40, {}),
    "daily": ("Daily", ["balanced"], max, 70, {}),
    "boost": ("Performance", ["performance", "balanced-performance"], max, None, {}),
}


