def save_look(look):
    try:
        LOOK_FILE.parent.mkdir(parents=True, exist_ok=True)
        part = LOOK_FILE.with_suffix(".tmp")
        part.write_text(json.dumps(look, indent=2))
        part.replace(LOOK_FILE)
    except OSError as err:
        raise ActionError(f"Could not save {LOOK_FILE}: {err}")


def background_source(look):
    """("image", path), ("scenes", None), ("art", None) or ("plain", None). Art stands in for a missing picture."""
    choice = look["background"]
    if choice == "plain":
        return "plain", None
    if choice == "picture" and look["picture"] and Path(look["picture"]).is_file():
        return "image", Path(look["picture"]).resolve()
    if choice == "scenes":
        return "scenes", None
    return "art", None


def scene_class(page):
    """CSS class that gives a tab its own wallpaper."""
    return "scene-" + TAB_SCENES.get(page, DEFAULT_SCENE)


