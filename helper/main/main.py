def main(argv):
    try:
        match argv[1:]:
            case ["set", "charge", mode]:
                with exclusive():
                    set_charge(mode)
            case ["set", "profile", name]:
                if name in HEAVY_PROFILES:
                    raise Fail(f"{name} needs the power action.")
                with exclusive():
                    set_profile(name)
            case ["power", "profile", name]:
                if name not in HEAVY_PROFILES:
                    raise Fail("Unknown power mode.")
                with exclusive():
                    set_profile(name)
            case ["set", "toggle", name, value]:
                with exclusive():
                    set_toggle(name, value)
            case ["lid", source, action]:
                with exclusive():
                    set_lid(source, action)
            case ["lock", name, value]:
                with exclusive():
                    set_lock(name, value)
            case ["oc-read"]:
                read_overclock()
            case ["oc", gpc, mem]:
                with exclusive():
                    set_overclock(gpc, mem)
            case ["read", "memory"]:
                read_memory()
            case ["watch", "fans"]:
                watch_fans()
            case ["watch", "mux"]:
                mux_report()
            case ["watch", "igpu"]:
                igpu_report()
            case ["gpu", "boot"]:
                with exclusive():
                    igpu_boot()
            case ["gpu", "nvidia"]:
                with exclusive():
                    set_envy_dgpu()
            case ["gpu", "mux", mode]:
                with exclusive():
                    set_mux(mode)
            case ["gpu", mode]:
                with exclusive():
                    switch_gpu(mode)
            case _:
                print("Usage: set charge|profile|toggle ... | lid battery|ac|button <action> | lock caps|num 0|1 | oc <gpu MHz> <memory MHz> | oc-read | read memory | power profile cooling|max-power | "
                      "gpu integrated|hybrid|nvidia | gpu mux dgpu|hybrid", file=sys.stderr)
                return 2
    except Fail as err:
        print(err, file=sys.stderr)
        return 3
    except OSError as err:
        print(f"System refused the change: {err}", file=sys.stderr)
        return 4
    return 0


