def daemon_lock_path():
    return Path(os.environ.get("XDG_RUNTIME_DIR") or f"/run/user/{os.getuid()}") / "loq-center-auto.lock"


def daemon_running():
    try:
        with open(daemon_lock_path(), "w") as handle:
            fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
            fcntl.flock(handle, fcntl.LOCK_UN)
        return False
    except BlockingIOError:
        return True
    except OSError:
        return False


def start_daemon():
    """Starts the background watcher unless it is already running."""
    if daemon_running():
        return
    try:
        subprocess.Popen([sys.executable, os.path.realpath(sys.argv[0]), "--daemon"],
                         stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                         stderr=subprocess.DEVNULL, start_new_session=True)
    except OSError as err:
        log(f"could not start the {SWITCH_NAME} service: {err}")


