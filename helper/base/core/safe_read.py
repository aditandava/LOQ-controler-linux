def safe_read(path):
    try:
        return Path(path).read_text().strip()
    except OSError:
        return None


def write(path, value):
    path.write_text(str(value) + "\n")


def safe_write(path, value):
    try:
        Path(path).write_text(str(value) + "\n")
        return True
    except OSError:
        return False


def find_bin(name):
    """Finds a system executable in CLEAN_ENV PATH (includes /usr/sbin for Debian/Ubuntu)."""
    return shutil.which(name, path=CLEAN_ENV["PATH"])


