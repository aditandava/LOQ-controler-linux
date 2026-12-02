#!/usr/bin/env python3
"""Build the shipped files from the section files.

    python3 tools/build.py           # write every output
    python3 tools/build.py --check   # fail if an output is stale (used by `make check`)

Each target is a folder with a manifest.txt that lists its section files in order.
The sections are joined as they are (no rewriting), so what you edit is what ships.
The work is done in tools/buildlib/: the target list (targets.py), joining (join.py) and
the generated wallpaper section (wallpapers.py).
"""
import sys

sys.dont_write_bytecode = True  # no __pycache__ folders in the source tree

from buildlib.paths import ROOT  # noqa: E402
from buildlib.targets import targets  # noqa: E402


def main(argv):
    check = argv[1:] == ["--check"]
    stale = []
    for rel, produce, mode in targets():
        out = ROOT / rel
        text = produce()
        if check:
            if not out.exists() or out.read_text(encoding="utf-8") != text:
                stale.append(rel)
            continue
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(text, encoding="utf-8")
        out.chmod(mode)
        print(f"built {rel}")
    if stale:
        print("Out of date (run: make build): " + ", ".join(stale), file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
