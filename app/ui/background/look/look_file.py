# ----------------------------------------------------------- background picture

LOOK_FILE = CONFIG_DIR / "loq-center" / "look.json"


BACKGROUNDS = {"scenes": "Scenes", "picture": "My picture", "plain": "Plain"}


# Which built-in scene (SCENE_SVG) each tab shows. A tab that is not listed (a plugin tab) uses "dashboard".
TAB_SCENES = {"dashboard": "dashboard", "power": "power", "auto": "auto",
              "display": "display", "graphics": "graphics", "system": "system"}


DEFAULT_SCENE = "dashboard"


def load_look():
    look = {"background": "scenes", "picture": None}
    try:
        data = json.loads(LOOK_FILE.read_text())
    except (OSError, ValueError):
        return look
    if isinstance(data, dict):
        if data.get("background") in BACKGROUNDS:
            look["background"] = data["background"]
        if isinstance(data.get("picture"), str):
            look["picture"] = data["picture"]
    return look


