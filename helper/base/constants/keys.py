KEY_LOCKS = {"caps": ("capslock", 58), "num": ("numlock", 69)}  # name -> (keyboard LED name, Linux key code)


LED_DIR = Path("/sys/class/leds")


EV_SYN, EV_KEY = 0, 1  # event types of linux/input-event-codes.h
