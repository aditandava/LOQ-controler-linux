# ------------------------------------------------------------- meters: sizes and limits

METER_ROUND = 1  # cairo.LINE_CAP_ROUND and cairo.LINE_JOIN_ROUND are both 1
METER_FPS = 30   # about 30 pictures a second is plenty for slow, calm motion

METER_BOX = {"temp": (160, 135), "load": (160, 135), "memory": (160, 135),
             "igpu": (160, 135), "dgpu": (160, 135), "vram": (160, 135),
             "battery": (160, 135), "power": (340, 110)}  # design box of each picture
METER_SIZE = {"temp": (112, 94), "load": (112, 94), "memory": (112, 94),
              "igpu": (112, 94), "dgpu": (112, 94), "vram": (112, 94),
              "battery": (112, 94), "power": (200, 64)}  # smallest size on screen (compact)

METER_TEMP_COOL, METER_TEMP_HOT = 25.0, 90.0  # degrees C drawn at the bottom and top of the gauge
METER_POWER_FULL = 80.0                       # watts drawn as the tallest, fastest waves


