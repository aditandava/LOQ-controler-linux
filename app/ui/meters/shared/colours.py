# ------------------------------------------------------------ Dashboard meters: shared parts
# Five animated pictures on the Dashboard cards (CPU temp, CPU load, memory, battery, battery
# power). These files hold what they share.
# Colours are (red, green, blue) from 0 to 1. Each picture is drawn in a design box and scaled
# to fit its card, so the same drawing works at any size.
# In this folder: colours (here), sizes, maths, view, drawing helpers and words.


def meter_hex(text):
    return tuple(int(text[i:i + 2], 16) / 255 for i in (1, 3, 5))


METER_NO_READING = meter_hex("#6b7686")  # grey: the machine gives no reading
METER_TEMP_STOPS = ((0.0, meter_hex("#34d399")), (0.45, meter_hex("#a3d65c")),
                    (0.70, meter_hex("#f5a524")), (1.0, meter_hex("#ef4444")))
METER_LOAD, METER_LOAD_LIGHT = meter_hex("#8b7cf6"), meter_hex("#c4bcff")
METER_MEMORY, METER_MEMORY_DEEP = meter_hex("#1f9e78"), meter_hex("#146b53")
METER_MEMORY_LIGHT, METER_MEMORY_SURFACE = meter_hex("#5eead4"), meter_hex("#6ee7b7")
METER_POWER, METER_POWER_LIGHT, METER_POWER_DARK = (
    meter_hex("#d99a2b"), meter_hex("#ffc762"), meter_hex("#8a5a1a"))
METER_BATTERY_GREEN, METER_BATTERY_AMBER, METER_BATTERY_RED = (
    meter_hex("#6aa832"), meter_hex("#f5a524"), meter_hex("#ef4444"))
METER_IGPU, METER_IGPU_LIGHT, METER_IGPU_DEEP = (
    meter_hex("#0ea5e9"), meter_hex("#7dd3fc"), meter_hex("#0369a1"))
METER_DGPU, METER_DGPU_LIGHT, METER_DGPU_DEEP = (
    meter_hex("#f97316"), meter_hex("#fdba74"), meter_hex("#c2410c"))
METER_VRAM, METER_VRAM_LIGHT, METER_VRAM_DEEP = (
    meter_hex("#3b82f6"), meter_hex("#93c5fd"), meter_hex("#1d4ed8"))


