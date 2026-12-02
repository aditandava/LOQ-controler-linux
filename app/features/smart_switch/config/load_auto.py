def load_auto():
    config = {"enabled": False, **{s: dict.fromkeys(AUTO_KEYS) for s in AUTO_SOURCES}}
    try:
        data = json.loads(AUTO_FILE.read_text())
    except (OSError, ValueError):
        return config
    if not isinstance(data, dict):
        return config
    config["enabled"] = data.get("enabled") is True
    for source in AUTO_SOURCES:
        saved = data.get(source)
        if isinstance(saved, dict):
            for key in AUTO_KEYS:
                config[source][key] = clean_auto_value(key, saved.get(key))
    if config["battery"]["profile"] in CHARGER_ONLY:  # saved by an older version
        config["battery"]["profile"] = "balanced"
    return config


def save_auto(config):
    try:
        AUTO_FILE.parent.mkdir(parents=True, exist_ok=True)
        part = AUTO_FILE.with_suffix(".tmp")
        part.write_text(json.dumps(config, indent=2))
        part.replace(AUTO_FILE)
    except OSError as err:
        raise ActionError(f"Could not save {AUTO_FILE}: {err}")


