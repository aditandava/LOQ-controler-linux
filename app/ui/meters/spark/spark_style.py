# ------------------------------------ live graph and card states: colours and limits per card

# (warm, hot) readings where a card changes its edge colour. Battery counts down instead.
CARD_LIMITS = {"cpu_temp": (70.0, 85.0), "cpu_use": (75.0, 92.0), "memory": (80.0, 92.0),
               "igpu": (80.0, 95.0), "dgpu": (80.0, 95.0), "vram": (80.0, 92.0),
               "watts": (35.0, 55.0)}
BATTERY_LIMITS = (30.0, 15.0)  # warm at or below 30 %, hot at or below 15 %, when not charging

SPARK_UNITS = {"cpu_temp": "°", "cpu_use": "%", "memory": "%", "igpu": "%", "dgpu": "%",
               "vram": "%", "battery": "%", "watts": " W"}
SPARK_DECIMALS = {"watts": 1}
SPARK_MIN_SPAN = {"cpu_temp": 12.0, "watts": 10.0}  # a flat line must not look like a mountain
SPARK_SPAN_DEFAULT = 25.0
SPARK_SLOTS = 40     # readings across the graph
SPARK_SLIDE = 0.8    # seconds the line takes to slide along when a new reading arrives
SPARK_FPS = 24

SPARK_FIXED = {"cpu_use": METER_LOAD, "memory": METER_MEMORY_LIGHT, "igpu": METER_IGPU,
               "dgpu": METER_DGPU, "vram": METER_VRAM, "watts": METER_POWER_LIGHT}


def spark_colour(key, value):
    """Line colour for a card: the temperature and battery lines change colour with the reading."""
    if value is None:
        return METER_NO_READING
    if key == "cpu_temp":
        return meter_ramp(METER_TEMP_STOPS, temp_level(value))
    if key == "battery":
        return (METER_BATTERY_RED if value <= BATTERY_LIMITS[1]
                else METER_BATTERY_AMBER if value <= BATTERY_LIMITS[0] else METER_BATTERY_GREEN)
    return SPARK_FIXED.get(key, METER_LOAD)


def card_severity(key, value, charging=False):
    """0 calm, 1 warm, 2 hot: how worried a card's edge should look."""
    if value is None:
        return 0
    if key == "battery":
        if charging:
            return 0
        return 2 if value <= BATTERY_LIMITS[1] else 1 if value <= BATTERY_LIMITS[0] else 0
    if key == "watts" and charging:
        return 0
    warm, hot = CARD_LIMITS.get(key, (None, None))
    if warm is None:
        return 0
    return 2 if value >= hot else 1 if value >= warm else 0


def live_values(data):
    """The newest reading of every Dashboard card from one refresh: {card: number or None}."""
    battery = data.get("battery") or {}
    memory = data.get("memory")
    gpus = data.get("gpus") or {}
    igpu, dgpu, vram = (gpus.get(k) or {} for k in ("igpu", "dgpu", "vram"))
    return {"cpu_temp": data.get("cpu_temp"), "cpu_use": data.get("cpu_use"),
            "memory": (memory[0] / memory[1] * 100.0) if memory and memory[1] else None,
            "igpu": igpu.get("load"), "dgpu": dgpu.get("load"), "vram": vram.get("pct"),
            "battery": battery.get("capacity"), "watts": battery.get("watts")}
