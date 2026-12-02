def display_info():
    mon = internal_monitor()
    if not mon:
        return None
    return {"name": mon["name"], "options": refresh_options(mon),
            "active": round(float(mon.get("refreshRate", 0)))}


