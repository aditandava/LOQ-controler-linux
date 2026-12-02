def watch_fans():
    """Prints the fan speeds every 2 seconds until the app closes its end of the pipe. Read only."""
    method = other_method()
    if not method or not fan_rpm(method):
        raise Fail("Fan speed is not available through acpi_call on this machine.")
    try:
        while True:
            print(json.dumps(fan_rpm(method)), flush=True)
            time.sleep(2)
    except BrokenPipeError:
        os._exit(0)


