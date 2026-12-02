def legion_fan_nodes():
    nodes = []
    for base in (SYS / "module/legion_laptop/drivers", SYS / "devices/platform"):
        if base.exists():
            nodes.extend(sorted(base.glob("**/fan_fullspeed")))
    seen, out = set(), []
    for n in nodes:
        r = str(n)
        if r not in seen and n.exists():
            seen.add(r)
            out.append(n)
    return out


