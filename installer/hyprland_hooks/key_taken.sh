key_taken() {
  command -v hyprctl >/dev/null || return 1
  hyprctl -j binds 2>/dev/null | /usr/bin/python3 -I -c 'import json, sys
try: binds = json.load(sys.stdin)
except ValueError: sys.exit(1)
hit = any(b.get("modmask") == 65 and str(b.get("key", "")).upper() == "L"
          and "LOQ Center" not in str(b.get("description", ""))
          and "loq-center" not in str(b.get("arg", "")) for b in binds)
sys.exit(0 if hit else 1)'
}

