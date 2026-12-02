# Hyprland's window rule syntax changed in 0.53: older versions use windowrulev2, newer ones
# "windowrule = float on, match:class ...". Prints the minor number (0.53.1 -> 53), or nothing.
hypr_minor() {
  { hyprctl version 2>/dev/null || Hyprland --version 2>/dev/null || true; } \
    | grep -oE '[0-9]+\.[0-9]+\.[0-9]+' | head -n 1 | cut -d. -f2 || true  # no Hyprland: print nothing
}

remove_hooks
bind_key=1
if key_taken; then
  bind_key=0
  say "SUPER+SHIFT+L is already in use, so no shortcut was added."
fi

if [ -f "$LUA_MAIN" ] && [ -f "$DATA/hypr/hyde.lua" ]; then
  if grep -qE '^return([^A-Za-z0-9_]|$)' "$LUA_MAIN"; then
    say "hyprland.lua ends with 'return', so it was not edited. Open LOQ Center from the app launcher."
  else
    cp "$LUA_MAIN" "$LUA_MAIN.before-loq-center"
    {
      if [ "$bind_key" -eq 1 ]; then
        echo 'hl.bind("SUPER + SHIFT + L", hl.dsp.exec_cmd(os.getenv("HOME") .. "/.local/bin/loq-center"), { description = "[Utilities] LOQ Center" })'
      fi
      echo 'hl.window_rule({ name = "loq-center", match = { class = "^(loq-center|dev[.]loqcenter[.]App)$" }, float = true, center = true })'
      # Starts the plug-in / unplug watcher at login. Wrapped so a Hyprland without this call cannot break the config.
      echo 'pcall(function() hl.on("hyprland.start", function() pcall(hl.exec_cmd, os.getenv("HOME") .. "/.local/bin/loq-center --daemon") end) end)'
    } > "$LUA_OWN"
    [ -z "$(tail -c1 "$LUA_MAIN")" ] || echo >> "$LUA_MAIN"
    {
      echo "$BEGIN"
      echo "pcall(dofile, [[$LUA_OWN]])"
      echo "$END"
    } >> "$LUA_MAIN"
    reload_hypr
    say "Hyprland rule added (backup: $LUA_MAIN.before-loq-center)"
  fi
elif [ -f "$CONF" ] && [ ! -f "$DATA/hypr/hyde.lua" ]; then
  [ -z "$(tail -c1 "$CONF")" ] || echo >> "$CONF"
  echo 'exec-once = $HOME/.local/bin/loq-center --daemon # loq-center' >> "$CONF"
  # Float and centre the window like the hyprland.lua path does. Each line ends in "# loq-center"
  # so that remove_hooks can delete it again.
  minor="$(hypr_minor)"
  if [ -n "$minor" ] && [ "$minor" -lt 53 ] 2>/dev/null; then
    echo 'windowrulev2 = float, class:^(loq-center|dev[.]loqcenter[.]App)$ # loq-center' >> "$CONF"
    echo 'windowrulev2 = center, class:^(loq-center|dev[.]loqcenter[.]App)$ # loq-center' >> "$CONF"
  else
    echo 'windowrule = float on, center on, match:class ^(loq-center|dev[.]loqcenter[.]App)$ # loq-center' >> "$CONF"
  fi
  if [ "$bind_key" -eq 1 ]; then
    echo 'bind = SUPER SHIFT, L, exec, $HOME/.local/bin/loq-center # loq-center' >> "$CONF"
    say "Shortcut added to userprefs.conf"
  fi
  reload_hypr
else
  say "No HyDE config recognised. Open LOQ Center from the app launcher."
fi

