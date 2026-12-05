def set_key_lock(name, value):
    helper("lock", name, value)
    return f"{KEY_LOCK_LABELS[name]}: {'on' if value == '1' else 'off'}"
