SPEED_OPTS = [(s, str(s)) for s in range(1, 5)]


# HyDE sync: off, or follow the theme with its lighter or its darker colours.
HYDE_MODE_OPTS = [("off", "Off"), ("light", "Light"), ("dark", "Dark")]


# Dark mode: how rich (0 to 1, higher = less white) and how bright (0 to 1) its colours are.
DARK_SATURATION = 0.95
DARK_VALUE = 0.70


EMPTY_PROFILE = {"colors": ["#FF0000", "#00FF00", "#0000FF", "#FF00FF"],
                 "effect": "Static", "brightness": 2, "speed": 1}


HIDIOCSFEATURE_33 = (3 << 30) | (33 << 16) | (ord("H") << 8) | 0x06


CONFIG_DIR = Path(os.environ.get("XDG_CONFIG_HOME") or Path.home() / ".config")


RGB_JSON = CONFIG_DIR / "loq-center" / "rgb.json"


THEME_FILE = CONFIG_DIR / "loq-center" / "theme.css"


