"""Joins the part files of one target, in the order its manifest.txt gives."""
import sys

from .paths import ROOT
from .wallpapers import GENERATED


def join_parts(folder):
    base = ROOT / folder
    names = [ln.strip() for ln in (base / "manifest.txt").read_text().splitlines()
             if ln.strip() and not ln.lstrip().startswith("#")]
    twice = sorted({n for n in names if names.count(n) > 1})
    if twice:
        sys.exit(f"{folder}/manifest.txt lists a file twice (it would ship twice): {', '.join(twice)}")
    names = [n for n in names if n not in GENERATED]
    missing = [n for n in names if not (base / n).is_file()]
    if missing:
        sys.exit(f"{folder}/manifest.txt lists missing files: {', '.join(missing)}")
    on_disk = {p.relative_to(base).as_posix() for p in base.rglob("*")
               if p.is_file() and p.name != "manifest.txt"}
    unlisted = sorted(on_disk - set(names))  # generated entries are not files
    if unlisted:
        sys.exit(f"{folder}: files not in manifest.txt (they would not ship): {', '.join(unlisted)}")
    order = [ln.strip() for ln in (base / "manifest.txt").read_text().splitlines()
             if ln.strip() and not ln.lstrip().startswith("#")]
    return "".join(GENERATED[n]() if n in GENERATED else (base / n).read_text(encoding="utf-8")
                   for n in order)
