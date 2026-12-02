"""Manifest entries that are made during the build instead of read from a part file."""
from .paths import ROOT


def scenes_part():
    """Python code holding the built-in tab wallpapers (assets/wallpapers/<tab>.svg)."""
    files = sorted((ROOT / "assets/wallpapers").glob("*.svg"))
    lines = ["# ------------------------------------------------ built-in wallpapers (generated)",
             "# Made by tools/build.py from assets/wallpapers/*.svg. Edit the .svg files, not this.",
             "SCENE_SVG = {"]
    for f in files:
        lines.append(f"    {f.stem!r}: {f.read_text(encoding='utf-8')!r},")
    lines += ["}", "", ""]
    return "\n".join(lines)


GENERATED = {"@generated:wallpapers": scenes_part}
