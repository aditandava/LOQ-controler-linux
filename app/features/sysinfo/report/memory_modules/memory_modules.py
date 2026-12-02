def memory_modules():
    """Asks the root helper for the memory chips' maker, part number and speed (needs the password)."""
    out = helper("read", "memory", timeout=60)
    try:
        modules = json.loads(out)
    except ValueError:
        raise ActionError("The helper gave an unexpected answer.")
    if not isinstance(modules, list) or not modules:
        raise ActionError("The firmware lists no memory modules.")
    return module_rows(modules)


