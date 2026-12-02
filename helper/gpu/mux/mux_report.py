def mux_report():
    """Read-only check for the terminal. Changes nothing."""
    method, firmware = mux_firmware()
    supported = True if method else (None if mux_unreachable() else False)  # None: unknown
    print(json.dumps({"supported": supported, "firmware": firmware,
                      "screen": panel_mode(), "pending": safe_read(MUX_PENDING),
                      "dgpu_check": dgpu_blocker() or "ok"}))


