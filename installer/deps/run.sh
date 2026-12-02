check_python_version() {
  local py=/usr/bin/python3
  [ -x "$py" ] || py="$(command -v python3 || true)"
  [ -n "$py" ] || die "python3 is required."
  "$py" -c 'import sys; sys.exit(0 if sys.version_info >= (3, 10) else 1)' \
    || die "Python 3.10 or newer is required (found $("$py" -V 2>&1))."
}

install_deps() {
  if command -v pacman >/dev/null; then deps_pacman
  elif command -v apt-get >/dev/null; then deps_apt
  elif command -v dnf >/dev/null; then deps_dnf
  elif command -v zypper >/dev/null; then deps_zypper
  else deps_other
  fi
  check_python_version
}

install_deps

