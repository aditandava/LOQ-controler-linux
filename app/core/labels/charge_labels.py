CHARGE_LABELS = {"Long_Life": "Battery care", "Standard": "Full charge", "Fast": "Rapid charge"}


PROFILE_LABELS = {
    "low-power": "Quiet", "quiet": "Quiet", "cool": "Cool", "balanced": "Balanced",
    "balanced-performance": "Balanced+", "performance": "Performance", "max-power": "Max power",
    "cooling": "Cooling", "ultra-saver": "Ultra saver", "custom": "Custom",
}


# Shown as a hover popup on each performance-mode button.
PROFILE_HELP = {
    "low-power": "Quiet\nFans stay slow and silent, CPU/GPU run cooler.\nLower performance. Good for browsing and light work.",
    "quiet": "Quiet\nFans stay slow and silent, CPU/GPU run cooler.\nLower performance. Good for browsing and light work.",
    "cool": "Cool\nKeeps temperatures down with a bit less speed.",
    "balanced": "Balanced\nEveryday mix of speed, noise and battery life.\nThe normal default mode.",
    "balanced-performance": "Balanced+\nA little more speed than Balanced, with slightly louder fans.",
    "performance": "Performance\nFaster CPU/GPU for games and heavy apps.\nFans get louder, more heat and power use. Needs the charger.",
    "max-power": "Max power\nMaximum performance: highest CPU/GPU power limits.\nFans loud, laptop runs hot and uses the most power. Needs the charger.",
    "cooling": "Cooling\nFans run at full speed to cool the laptop fast.\nPerformance is kept low so it cannot heat up. Needs the charger.",
    "ultra-saver": "Ultra saver\nLongest battery life: Quiet mode, no CPU turbo, about half CPU speed.\nFans slow, laptop feels sluggish.",
}


CHARGER_ONLY = ("performance", "max-power", "cooling")  # not offered on battery


PPD_NAMES = {"low-power": "power-saver", "balanced": "balanced", "performance": "performance"}


