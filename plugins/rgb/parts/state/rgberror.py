class RGBError(Exception):
    pass


def _read(path):
    try:
        return Path(path).read_text().strip()
    except (OSError, UnicodeError):
        return None


def file_stamp(path):
    """When a file was last written (0 if it is missing): a cheap way to see that it changed."""
    try:
        return Path(path).stat().st_mtime_ns
    except OSError:
        return 0


_HEX_COLOUR = re.compile(r"#[0-9A-Fa-f]{6}")


def _clean_colors(raw):
    """Exactly four #RRGGBB colours; anything missing or malformed takes the default for its zone."""
    raw = list(raw) if isinstance(raw, (list, tuple)) else []
    raw += [None] * (4 - len(raw))
    return [c if isinstance(c, str) and _HEX_COLOUR.fullmatch(c) else EMPTY_PROFILE["colors"][i]
            for i, c in enumerate(raw[:4])]


