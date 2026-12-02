work="$(mktemp -d)"
trap 'rm -rf "$work"' EXIT

# Run from a copy of the project: build everything again, so an old src folder is never installed.
# The build happens in a throwaway copy, because it rewrites this script while it is running.
if [ -n "$SELF_DIR" ] && [ -f "$SELF_DIR/tools/build.py" ]; then
  say "Deleting old build files and building again"
  fresh="$work/project"
  mkdir -p "$fresh"
  cp -a "$SELF_DIR/." "$fresh/"
  rm -rf "$fresh/src" "$fresh/loq_controller_install.sh" "$fresh/loq_rgb.sh" "$fresh/plugins/rgb/rgb.py"
  find "$fresh" -name __pycache__ -type d -prune -exec rm -rf {} +
  PYTHONDONTWRITEBYTECODE=1 /usr/bin/python3 "$fresh/tools/build.py" >/dev/null \
    || die "Build failed, so nothing was installed. Fix the error above."
  SELF_DIR="$fresh"
fi

# The program files live in the src folder of the project. Use them from next to this script
# when it was cloned, otherwise download them.
for part in loq-center loq-center-helper dev.loqcenter.policy loq-center.dcol; do
  get_source "src/$part" "$work/$part" \
    || die "Could not get src/$part. Check your internet connection and that the file is in the src folder of the GitHub project."
done

say "Checking the files"
/usr/bin/python3 -I -c 'import sys
for f in sys.argv[1:]: compile(open(f, encoding="utf-8").read(), f, "exec")' \
  "$work/loq-center" "$work/loq-center-helper" || die "A file is damaged. Download the installer again."
/usr/bin/python3 -c 'import gi; gi.require_version("Gtk", "3.0"); from gi.repository import Gtk' \
  >/dev/null 2>&1 || die "Python GTK3 does not load. Install python-gobject/gtk3 (or python3-gi) and try again."

