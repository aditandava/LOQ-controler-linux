# Architecture and where to edit

You edit **section files**. `python3 tools/build.py` (or `make build`) joins them into the
single files that get installed. Never edit the built files; they are overwritten.

| You edit | Built into | Runs as |
|---|---|---|
| `app/**`                | `src/loq-center`            | the GTK window, `--status`, `--daemon` (normal user) |
| `helper/**`           | `src/loq-center-helper`     | root, through `pkexec`, whitelisted actions only |
| `assets/dev.loqcenter.policy` | `src/dev.loqcenter.policy` | polkit rules for the helper |
| `assets/wallpapers/*.svg` | embedded in `src/loq-center` as `SCENE_SVG` | the built-in tab wallpapers |
| `assets/loq-center.dcol`| `src/loq-center.dcol`       | HyDE wallbash theme template |
| `installer/**.sh`        | `loq_controller_install.sh` | installer / uninstaller |
| `plugins/rgb/**`        | `plugins/rgb/rgb.py` and `loq_rgb.sh` | optional RGB tab (plugin + udev rules) |

`src/`, `loq_controller_install.sh` and `loq_rgb.sh` are committed on purpose: the installer
downloads `src/*` from GitHub, and users run the two scripts directly.

Each folder has a `manifest.txt` with the join order. A new section file must be added there
(the build refuses files that are not listed).

All files of one target share a single namespace after joining: there are no imports between
section files, and every top-level name must be unique. Order matters only for code that runs on
load (constants that use other constants, and mixins that must come before their class).

## Small modules

Every section file is kept small on purpose: **one job per file, about 30 lines at most.** A file
holds one function, one small class, or a few related constants. A change then touches a few lines in
one place, and a file name tells you what is inside.

- A section that used to be one larger file is now a **folder with the same name** (`helper/gpu/mux.py`
  became `helper/gpu/mux/`). Its pieces are listed in `manifest.txt` in the same order the old file had.
- A piece is named after its first definition (`set_mux.py`, `draw_blades.py`, `read_memory.py`).
- Pieces are cut only between top-level definitions, so every piece compiles on its own (`make check`
  compiles each one, and runs `bash -n` on each shell piece).
- Joining the pieces gives the same text as the old file, so `src/loq-center`, `src/loq-center-helper`,
  `plugins/rgb/rgb.py`, `loq_controller_install.sh` and `loq_rgb.sh` did not change when the code was split.
- A single function or class that is longer than 30 lines stays in one file, because a class body cannot
  be cut across files. These are the mixin classes of the window and the RGB tab, a few drawing
  functions, `helper/main/main.py` and the big cooling functions. Splitting them means a real refactor
  (several smaller mixins), not just moving text.

**Add a module:** create the file, add one line for it in the folder's `manifest.txt` at the place where
it must run, and run `make check`. **Split a file that grew:** make a folder with its name, move each
definition into its own file, list them in the manifest where the old file was, and run `make build`.
The built files must not change; `git diff --stat` on `src/` should show nothing.

## app/ — LOQ Center

| Path | What it holds |
|---|---|
| `core/header.py` | shebang, licence notice, docstring, imports |
| `core/paths/`, `labels/`, `idle_defaults/` | constants, one small file per group (`ENVYCONTROL` resolves across system PATH) |
| `core/files.py`, `process/` | `ActionError`, `read`; `log`, `run`, `helper()` (pkexec call) one per file |
| `core/main.py` | `main()` and CLI flags |
| `features/battery/` | time left (`estimate/`), battery info (`info/`), charge mode (`charge/`) |
| `features/sysinfo/` | System tab facts: PCI names (`pci/`), one folder per card (`hardware/`), GPU rows, the whole report, memory modules and NVIDIA memory (`report/`) |
| `features/overclock/` | NVIDIA clock offsets: `read_overclock`, `set_overclock`, the button list (`oc_options`) |
| `features/locks/` | Caps Lock and Num Lock: state from the keyboard LEDs (`key_lock_info`), `set_key_lock` |
| `features/idle/` | hypridle process and config (`hypridle/`), sleep timer (`timer/`) |
| `features/lid/` | what closing the lid and pressing the power button do: reads the running systemd-logind, the note under the buttons, `set_lid_action` |
| `features/performance/` | what the machine offers (`detect/`), profiles (`profiles/`) |
| `features/graphics/` | NVIDIA state (`status/`), GPU / MUX switching (`switching/`) |
| `features/sensors/` | temperature and fans (`thermal/`), GPU temperature (`gpu_temp/`), CPU, memory, `snapshot()` (`system/`), on-demand sub-window telemetry and rolling history (`details/`) |
| `features/smart_switch/` | `config/`, `apply.py`, background `daemon/` |
| `features/*/` | Fn lock and camera, backlight (`brightness/`), display (`display/`), presets (`presets/`) |
| `ui/theme/` | colours, CSS in `rules/`, `build_css` |
| `ui/background/` | saved choice (`look/`), built-in scenes, generated art (`art/`), own picture (`picture/`) |
| `ui/controls/` | `Choice` and `Dropdown` widgets |
| `ui/fan_wheel/` | speed and colour (`speed/`), casing (`housing/`), glow, blades, trails, airflow and hub (`rotor/`), one whole fan (`drawing/`), animated widget (`widget/`) |
| `ui/meters/` | the animated Dashboard pictures: shared colours, sizes, maths, drawing helpers and words (`shared/`), one folder per card (`temp/`, `load/`, `memory/`, `battery/`, `power/`), the GPU cards (`gpu_die/` is the chip die that `igpu/` and `dgpu/` colour in, `vram/` is the memory matrix), animated widget (`widget/`) |
| `ui/start_gui.py` | GTK bootstrap |
| `ui/window/widgets/` | widget builders, title/tab/status rows, plugin loading, the slim animated scrollbar (`slim_scroll/`) |
| `ui/window/tabs/` | the tabs: `dashboard.py`, `fan_card.py`, `power.py`, `smart_switch/`, `display/`, `graphics/`, `system.py` |
| `ui/window/subwindows/` | clickable Dashboard card sub-windows: `sparkline.py`, `core_bars.py`, `helpers.py`, `cpu_temp.py`, `cpu_load.py`, `memory.py`, `battery.py`, `power.py`, `manager.py` |
| `ui/window/refresh/` | periodic refresh (`loop.py`) and the `show_*` methods that fill the tabs |
| `ui/window/actions.py`, `theme_loader.py`, `events.py` | busy state and background work, CSS loading and following HyDE live, key/close |
| `ui/window/size.py`, `window.py` | fitting the window to the screen; `class Window(...mixins)` and its constructor |

### Add a new tab
1. Create `app/ui/window/tabs/mytab.py` with `class MyTabMixin:` and a `build_mytab(self)` method
   (use `self.page(...)`, `self.card(...)`, `self.add(...)`).
2. Add `MyTabMixin` to the bases in `ui/window/window.py` and call `self.build_mytab()` where the
   other pages are built in `Window.__init__`.
3. For periodic updates, add a `show_mytab(self, data)` method in `ui/window/refresh/` and call it
   from `show_data` in `refresh/loop.py`.
4. Put the system access in `app/features/mytab.py`; if it needs root, add an action to
   `helper/` **and** `assets/dev.loqcenter.policy`.
5. List the new files in `app/manifest.txt` (feature file before the mixin, mixin before `window.py`).

### Scrolling
Every tab page is made by `page()` in `ui/window/widgets/basic.py`. It hides GTK's own scrollbar
(`Gtk.PolicyType.EXTERNAL`: the page still scrolls with wheel, touchpad, keys and Tab focus) and puts
`SlimScroll` on top (`slim_scroll/`). That is a thin overlay strip on the right edge: a 4 px thumb that fades in
while the page moves, grows to 8 px and gets a faint track under the pointer, can be dragged, glides when the track is
clicked and fades out after about a second. Its colours come from `loq_fg` / `loq_accent`, so it follows the theme. It
is hidden while the page fits the window, and everything is instant when GTK animations are off.
Inside the folder: `constants.py` (sizes and times), `maths/` (`thumb_geometry` / `value_for_thumb`, tested without a
display), `widget.py` (`class SlimScroll`) and its parts `animation.py`, `follow.py`, `pointer.py` and `drawing/`.

### Following HyDE live
`ThemeMixin.watch_theme()` (`ui/window/theme_loader.py`) watches `~/.config/loq-center` with a `Gio` file monitor. When
`theme.css` or `rgb.json` changes (written in place, swapped in by rename, or written in pieces) it waits 250 ms for the
writing to stop, reloads the CSS and calls every callback registered with `ui.on_theme_change(callback)`. The 2 s tick
stays as a fallback and does the same when it sees a new `theme.css`. A plugin that wants to follow the theme registers
there; the RGB tab does, and polls once a second on a LOQ Center that is too old to have `on_theme_change`.

### Tab wallpapers
Each tab has its own built-in SVG in `assets/wallpapers/<tab>.svg` (`dashboard`, `power`, `auto`,
`display`, `graphics`, `system`). `tools/buildlib/wallpapers.py`
embeds them into the app (the `@generated:wallpapers` line in `app/manifest.txt`). At runtime
`prepare_scenes()` draws each one to a PNG in `~/.cache/loq-center/` (needs `librsvg`) and
`Window.apply_scene()` switches the window's `scene-<tab>` CSS class when the tab changes.
To add a scene for a new tab: add `assets/wallpapers/<page>.svg` and a line in `TAB_SCENES`
(`app/ui/background/look/`). A tab without a scene (plugin tabs) shows the dashboard one.
The HyDE wallpaper is no longer used; HyDE is only used for the colour theme.

### GPU and VRAM pictures
The iGPU, dGPU and VRAM cards use the same `MeterView` and the same 160 x 135 design box as the other meters, and
they are listed in `METER_DRAW` (`ui/meters/widget/meter_draw.py`). `draw_gpu_die()` (`ui/meters/gpu_die/`) draws one
chip die inside a load ring: 16 shader cores light up in the order of `GPU_CORE_ORDER` as the load grows, a diagonal
shimmer sweeps over the lit cores, they flicker a little above 60 % load, and pulses run in along the pins faster
with load. `draw_meter_igpu` and `draw_meter_dgpu` only choose the colours (sky blue and orange; grey without a
reading). `draw_meter_vram` (`ui/meters/vram/`) draws a 9 x 9 matrix of memory cells in a round window. The cells fill
from the bottom, the top of the fill ripples, a few filled cells blink like memory writes (`vram_hash` gives a
repeatable blink, no random numbers), and a 24-piece ring shows the percentage. Empty cells are added to one path and
filled once, so a frame costs about 110 fills at most. Both pictures keep to `METER_FPS` (30), and `MeterArt` still
holds them still when GTK animations are off. To change the look, edit the draw files; the unit tests in
`tests/test_gpu_meter_drawing.py` check the colours, the light-up order and that every state draws.

### NVIDIA offset to overclock (Graphics tab)
The card "NVIDIA offset to overclock" sets the GPU and memory clock offsets through NVIDIA's NVML library, the same driver
interface other Linux tuning tools use. It is not a BIOS setting and it does not touch the BIOS. CPU overclocking is not
offered: Linux has no safe, supported way to do it on this laptop.
- **Reading** (`oc-read`, helper action, no password): offsets, the range the driver allows and persistence mode, as JSON.
  It wakes the GPU, so it only runs when the user presses "Read GPU clocks", like the sensor read.
- **Writing** (`helper/oc/set_overclock.py`, action `oc <gpu MHz> <memory MHz>`, root, `auth_admin_keep`): checks the
  numbers (hard limits +-250 GPU, +-500 memory, then the driver's own range), turns on persistence mode, sets both
  offsets, reads them back, and undoes the change if anything fails. It then opens a fresh NVML session and checks the
  offsets survived, because the driver forgets them when the GPU powers down. Back to stock (0, 0) turns persistence mode
  off again so the GPU can sleep.
- **NVML** is called through `ctypes` (`helper/oc/nvml.py`), so no extra Python package is needed. A driver without the
  offset functions (older than 555) gives a clear message.
- **Buttons** (`core/labels/oc_labels.py`): GPU 0/+50/+100/+150/+200 MHz, memory 0/+100/+200/+300/+400 MHz, cut to the
  driver's range. A value set elsewhere is shown as its own button. Raising a clock asks first.
- Offsets are never applied at boot, so a bad value is cleared by a reboot.

### Keyboard locks (Display tab)
The Display tab card "Keyboard locks" holds Caps Lock, Num Lock and Fn lock. Each row appears only when the machine has it.
- **Caps and Num Lock, reading** (`features/locks/key_lock_info.py`): the LEDs `/sys/class/leds/*::capslock` and
  `*::numlock`. A lock is on when any keyboard shows it on, so it follows the physical key within a refresh. A lock with
  no LED is hidden, because its state could not be shown or checked.
- **Caps and Num Lock, writing** (`helper/keys/`, root, action `lock caps|num 0|1`): Linux has no switch for the lock
  state, only for the LED. The helper finds the `/dev/input/event*` node next to the LED (`lock_devices`, built-in
  keyboard first), writes a press and a release of the key into it (`inject_key`), and waits up to 1.5 s for the LED to
  change. The kernel passes that to every reader of the device, so the desktop sees an ordinary keypress on the real
  keyboard, with its own lock state and LEDs. That works the same on Hyprland, other Wayland compositors, X11 and the
  text console, and needs no extra program or module. It never presses when the lock is already as asked, and tries a
  second keyboard (for example a USB one) only when the first did not change the LED. The press goes to the focused
  window, which is LOQ Center itself after a click.
- **Polkit:** `dev.loqcenter.lock` (argv1 `lock`) is `allow_active yes`, like the other switches. It can only press these
  two keys.
- **Fn lock** is the existing `fn_lock` device switch (`features/toggles.py`, helper `set toggle`, the ideapad driver's
  `fn_lock` file). It is only drawn inside this card; the Device switches card now holds only the camera.

### Lid and power button
The Power tab card "Lid and power button" has three rows: lid closed on battery, lid closed on the charger, and power
button pressed. Each offers Sleep (`suspend`), Power off (`poweroff`), Hibernate (only when logind says
`CanHibernate`, or when it is already set) and Do nothing (`ignore`).
- **Reading** (`features/lid/lid_info.py`): one `busctl get-property` call asks the *running* systemd-logind for
  `HandleLidSwitch`, `HandleLidSwitchExternalPower`, `HandleLidSwitchDocked` and `HandlePowerKey`, so the card shows what
  really happens, whichever file set it. `None` (card hidden) without `busctl`, without a lid switch or when logind does not
  answer. A value LOQ Center has no button for (for example `lock`) highlights nothing and is named in the note.
  `lid_slow_facts()` remembers "can hibernate" and the Hyprland rule scan for 30 s.
- **Writing** (`helper/lid/set_lid.py`, root, action `lid battery|ac|button <action>`): reads the current values from
  logind, changes one, writes all three keys to `/etc/systemd/logind.conf.d/90-loq-center-lid.conf` (written to a temp file
  and renamed), sends logind `SIGHUP` (`systemctl kill -s HUP systemd-logind`; no session is touched), and waits up to
  4 s until logind reports the new values. If it never does, the old file is put back, logind reloaded again, and the error
  names any other `logind.conf.d` file that sets a lid action.
- **Polkit:** `dev.loqcenter.lid` (argv1 `lid`) uses `auth_admin_keep`: one password, remembered for a few minutes.
- **Questions:** Power off and Do nothing on the *lid* ask for confirmation (`LID_WARNINGS`); the power button does not.
- **Notes:** the docked rule (external screen) is shown as read; a Hyprland config bind on the Lid Switch or `XF86PowerOff`
  is reported, because it runs in addition to logind.
- **Uninstall** removes the drop-in and reloads logind, so the system default returns.

### Dashboard sub-windows
Each of the five Dashboard meter cards (`cpu_temp`, `cpu_use`, `memory`, `battery`, `watts`) is wrapped
in `clickable_card()` (`ui/window/tabs/dashboard.py`) using a transparent `Gtk.EventBox` placed above child
widgets (`set_above_child(True)`), so clicking anywhere on the card opens its `Gtk.Window` sub-window
(`SubWindowsMixin` in `ui/window/subwindows/manager.py`). Open sub-windows inherit `.loq` and `.subwin`
styling, support a **Pin** (`set_keep_above`) toggle and `Escape` to close, and receive live updates from
`RefreshMixin.show_data()`. `MetricHistory` (`features/sensors/details/metric_history.py`) tracks rolling
samples for the Cairo `SparklineWidget` and session Min/Avg/Max, while `detail_snapshot()` only reads
per-core, per-sensor, process, and hardware details for sub-window keys that are currently open.

## helper/ — root helper

| Path | What it holds |
|---|---|
| `base/` | imports, constants (`constants/`), `Fail`, `find_bin`, safe read/write (`core/`) |
| `hardware/` | finding kernel nodes: profile (`profile_nodes/`), fans and `nvidia-smi` (`fan_gpu_nodes/`), memory (`memory_modules/`) |
| `charge.py`, `power_limits.py` | charge mode, firmware power limits |
| `lid/` | lid and power-button actions: writes `/etc/systemd/logind.conf.d/90-loq-center-lid.conf`, reloads logind with SIGHUP, checks logind took it and undoes the file if not |
| `fans/` | ACPI calls (`acpi/`), fan control (`control/`) |
| `cooling/` | save state, CPU and dynamic GPU clock limits (`limit_cpu/`, `limit_gpu/`), apply, restore |
| `profiles/` | write a profile (`write/`), Max power, Ultra saver, switches |
| `gpu/` | panel detection (`panel/`), MUX (`mux/`), iGPU (`igpu/`), envycontrol |
| `main/` | the whitelist of actions (`main.py`) and the entry point (`entry_point.py`) |

Only whitelisted actions in `main/main.py` exist. Add the function in the matching folder (one file per
function), add a `case` in `main()`, and a polkit action in `assets/dev.loqcenter.policy`.

## installer/ — `loq_controller_install.sh`
`header.sh`, `lib/` (shell functions), `uninstall.sh`, `deps/` (one file per package manager, Python 3.10+ check in `run.sh`, `pkexec`/`policykit-1` fallback in `apt.sh`, and `acpi_call` + Secure Boot MOK signing in `acpi_call/`, one function per file),
`app/` (download, install, icon, menu entry), then the HyDE theme, Hyprland hooks (`hyprland_hooks/`, one function per file) and `finish.sh`.

## plugins/rgb — optional RGB tab
`parts/` holds the plugin, built into `plugins/rgb/rgb.py`; LOQ Center's `load_plugins` calls its
`register(ui)`. Inside: `base/` (imports, constants, CSS), `device/` (discovery, packet, transport),
`tab/` (one mixin per card, plus refresh, actions and the mode selector), `state/`, `colors/`, `hyde_sync/`.
`installer/` is the template for `loq_rgb.sh`, where `@@RULES@@` and `@@PLUGIN@@` are filled in.
Add a keyboard PID in `70-ite-kbd.rules` *and* in `parts/base/constants.py` (`ITE_PIDS`, in `base/constants/`).
The rule file's number must stay below 73, because systemd's `73-seat-late.rules` is what turns the
`uaccess` tag into access for the logged-in user. The installer removes the old `99-` file.

**Wallpaper sync (Off / Light / Dark; was "HyDE sync"):** `assets/loq-center.dcol` sits in HyDE's `wallbash/always/` folder, so HyDE
re-renders it on every theme, wallpaper and mode change. Its first line runs `rgb.py --hyde-sync` after `theme.css`
is written. The template writes two shades per keyboard zone, `loq_rgb1..4` and `loq_rgb1..4_alt`; Light takes the
brighter one (`pick_tone` in `colors/`). Dark takes the hue of the deeper one and makes it rich and darker
(`DARK_SATURATION`, `DARK_VALUE` in `base/constants/`), because LEDs show pale colours as nearly white.
Grey themes stay grey. The choice is `hyde_mode` in
`~/.config/loq-center/rgb.json` (`off`, `light`, `dark`; default `light`; the older `hyde_auto` is still read).
While synced, the keyboard is Static in those colours (brightness is `hyde_brightness`), the effect, speed,
zone and profile controls are hidden, and saved profiles are neither used nor changed.

**Any wallpaper tool:** `parts/wallpaper_sync/` finds the current wallpaper (Caelestia state file, swww, hyprpaper,
swaybg, `$LOQ_WALLPAPER` or `~/.config/loq-center/wallpaper_path`), takes four colours from it and writes `theme.css` with the
same names HyDE's template writes. `rgb.py --wallpaper-watch` runs it on every change (a systemd user service, or an
autostart entry without systemd). The check time (`watch_seconds` in `rgb.json`, 1/2/5/10, default 2) is set in the RGB tab and
hidden when `~/.config/hyde` exists. After a change it waits `HYDE_GRACE_SECONDS`: if HyDE rewrote `theme.css` in that time,
only the keyboard is updated from HyDE's colours, so HyDE and the watcher never fight.

**Any wallpaper tool:** `parts/wallpaper_sync/` finds the current wallpaper (Caelestia state file, swww, hyprpaper,
swaybg, `$LOQ_WALLPAPER` or `~/.config/loq-center/wallpaper_path`), takes four colours from it and writes `theme.css` with the
same names HyDE's template writes. `rgb.py --wallpaper-watch` runs it on every change (a systemd user service, or an
autostart entry without systemd). After a change it waits `HYDE_GRACE_SECONDS`: if HyDE rewrote `theme.css` in that time,
only the keyboard is updated from HyDE's colours, so HyDE and the watcher never fight.

The selector lives in `parts/tab/mode_switch/`: `motion/` (sliding pill maths, colour blending), `icons/`,
`drawing/` (Cairo), `widget.py` (`class ModeSwitch`) and its parts `animate.py`, `colours.py` and `input.py`. It follows the GTK "enable animations" setting.
The pill colours are cached (`ModeSwitch.shades`) and re-read only when `theme.css` has changed or LOQ Center says so
(`reload_colours`, see "Following HyDE live"); a new theme is not shown with a jump, the pill fades from the colours on
screen to the new ones in `MODE_FADE_SECONDS`, on the same timer as the slide. Nothing needs a reload or a restart.

## tools/ — build and checks

| Path | What it holds |
|---|---|
| `build.py` | the command: build, or `--check` |
| `buildlib/targets.py` | the list of files that are built |
| `buildlib/join.py` | joins one folder by its `manifest.txt` |
| `buildlib/wallpapers.py` | the generated wallpaper section |
| `buildlib/paths.py` | project folder and file mode |
| `check.py` | what `make check` runs after building |

`docs/LOQ Center file guide.md` lists every file, its size, and what it covers (one row per small module).

## Checks
`make check` rebuilds, compiles every section, runs `bash -n` on the scripts and on every installer piece, and the 332 unit tests
in `tests/`. The GTK window itself needs a desktop session: use `make run`.

Tests are in small `tests/test_*.py` files, one subject each. Set-up that several of them share is in
`tests/case_*.py`; `tests/helpers.py` loads the built programs.
