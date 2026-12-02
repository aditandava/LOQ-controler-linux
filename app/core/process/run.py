def run(cmd, timeout=15):
    """Run a command and never raise. Returns (code, stdout, stderr)."""
    try:
        done = subprocess.run(cmd, capture_output=True, text=True, errors="replace", timeout=timeout)
        return done.returncode, done.stdout.strip(), done.stderr.strip()
    except FileNotFoundError:
        return 127, "", f"{cmd[0]} is not installed"
    except subprocess.TimeoutExpired:
        return 124, "", f"{cmd[0]} did not answer in time"
    except OSError as err:
        return 126, "", str(err)


def have(tool):
    return shutil.which(tool) is not None


