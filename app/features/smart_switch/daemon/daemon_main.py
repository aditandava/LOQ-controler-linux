def daemon_main():
    try:
        handle = open(daemon_lock_path(), "w")
        fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        print("The background service is already running.")
        return 0
    except OSError as err:
        print(f"Cannot start the background service: {err}", file=sys.stderr)
        return 1
    try:
        return run_daemon()
    except KeyboardInterrupt:
        return 0
    finally:
        handle.close()


