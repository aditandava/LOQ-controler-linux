def battery_words(battery):
    """The Battery card's pill: '3h 07m', '1h 05m to ~80%', or the status without an estimate."""
    text = hours_text(battery["hours"])
    if text is None:
        return battery["status"]
    stop = battery.get("stop", 100)
    if battery["status"] == "Charging" and stop < 100:
        text += f" to {'~' if battery.get('stop_approx') else ''}{stop}%"
    return text


