def profile_info():
    node, choices_node = platform_profile_nodes()
    if node is not None:
        current = read(node)
        choices = (read(choices_node) or "").split()
        if current and choices:
            return _profile_result(choices, current)
    if have("powerprofilesctl"):
        code, out, _ = run(["powerprofilesctl", "list"], timeout=5)
        choices = [k for k, v in PPD_NAMES.items() if re.search(rf"^\*?\s*{v}:", out, re.M)]
        if code == 0 and choices:
            _, now, _ = run(["powerprofilesctl", "get"], timeout=5)
            active = next((k for k, v in PPD_NAMES.items() if v == now), None)
            info = _profile_result(choices, None)
            if not override_state():
                info["active"] = active
            return info
    if cooling_available():
        return _profile_result([], None)
    return None


