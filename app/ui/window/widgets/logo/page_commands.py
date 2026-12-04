def page_commands():
    """The ways to open the project page, best first: the desktop's own opener, then $BROWSER,
    then any browser found on the machine."""
    commands = [["xdg-open", REPO_URL], ["gio", "open", REPO_URL]]
    for entry in os.environ.get("BROWSER", "").split(":"):
        parts = entry.split()
        if not parts:
            continue
        if any("%s" in part for part in parts):
            parts = [part.replace("%s", REPO_URL) for part in parts]
        else:
            parts.append(REPO_URL)
        commands.append(parts)
    commands += [[name, REPO_URL] for name in LOGO_BROWSERS]
    return [command for command in commands if shutil.which(command[0])]


def run_page_commands(commands):
    """Tries each command until one takes the page. True when one did."""
    for command in commands:
        try:
            proc = subprocess.Popen(command, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                                    stderr=subprocess.DEVNULL, start_new_session=True)
        except OSError:
            continue
        try:
            if proc.wait(timeout=4) == 0:
                return True
        except subprocess.TimeoutExpired:
            return True  # still running: the browser took the page and stays open
    return False
