"""General app behaviour: command line, helpers, wallpapers, GPU, the window."""
import unittest

from helpers import load

app = load("src/loq-center", "loq_center_app")


class AppTests(unittest.TestCase):
    def test_version_and_cli(self):
        self.assertRegex(app.VERSION, r"^\d+\.\d+")
        self.assertEqual(app.main(["loq-center", "--version"]), 0)
        self.assertEqual(app.main(["loq-center", "--bogus"]), 2)

    def test_colour_helpers(self):
        self.assertEqual(app.hex_rgb("#FF8000"), (255, 128, 0))
        self.assertEqual(app.mix((0, 0, 0), (100, 200, 50), 0.5), (50, 100, 25))

    def test_blades_never_seem_to_turn_backwards(self):
        per_frame = app.spin_rate_for(1.0) * 360 / 60  # degrees at 60 frames per second
        self.assertLess(per_frame, 360 / app.FAN_BLADES / 2)
        self.assertEqual(app.spin_rate_for(0), 0.0)
        # at the real drawing rate (FAN_FPS) the blades still never seem to turn backwards
        self.assertLess(app.spin_rate_for(1.0) * 360 / app.FAN_FPS, 360 / app.FAN_BLADES / 2)
        self.assertEqual(app.flow_rate_for(0), 0.0)
        self.assertGreater(app.flow_rate_for(1.0), app.flow_rate_for(0.1))
        self.assertEqual(app.streak_rate_for(0), 0.0)

    def test_fan_level(self):
        self.assertEqual(app.fan_level(None), 0.0)
        self.assertEqual(app.fan_level(0), 0.0)
        self.assertEqual(app.fan_level(10_000), 1.0)
        self.assertLess(app.fan_level(2000), app.fan_level(4000))

    def test_every_tab_has_its_own_builtin_wallpaper(self):
        import re
        from pathlib import Path
        pages = set()
        for f in (Path(__file__).resolve().parent.parent / "app/ui/window").rglob("*.py"):
            pages |= set(re.findall(r'self\.page\("(\w+)"', f.read_text()))
        self.assertEqual(pages, {"dashboard", "power", "auto", "display", "graphics", "system"})
        for page in pages:
            self.assertIn(app.TAB_SCENES[page], app.SCENE_SVG)
        self.assertEqual(len(set(app.SCENE_SVG.values())), 6)  # six different pictures
        for svg in app.SCENE_SVG.values():
            self.assertTrue(svg.lstrip().startswith("<?xml") and "</svg>" in svg)

    def test_scene_css_and_defaults(self):
        from pathlib import Path
        css = app.build_css("", None, {"power": Path("/tmp/x.png")})
        self.assertIn("window.loq.scene-power", css)
        self.assertIn("file:///tmp/x.png", css)
        self.assertEqual(app.scene_class("rgb"), "scene-dashboard")  # plugin tab falls back
        self.assertEqual(app.scene_class("graphics"), "scene-graphics")
        self.assertEqual(app.BACKGROUNDS.get("scenes"), "Scenes")
        self.assertNotIn("wallpaper", app.BACKGROUNDS)

    def test_sleeping_gpu_is_never_woken(self):
        saved = app.nvidia_state, app.run, app.hwmon_gpu_temperature
        calls = []
        try:
            app.hwmon_gpu_temperature = lambda: None
            app.run = lambda cmd, timeout=15: calls.append(cmd) or (0, "47", "")
            gpu = app.GpuTemp()
            app.nvidia_state = lambda: "suspended"
            self.assertEqual(gpu.reading(), ("sleep", None))
            app.nvidia_state = lambda: "off"
            self.assertEqual(gpu.reading(), ("off", None))
            self.assertEqual(calls, [])
            app.nvidia_state = lambda: "active"
            self.assertEqual(gpu.reading(), ("ok", 47.0))
            self.assertEqual(gpu.reading(), ("ok", 47.0))
            self.assertEqual(len(calls), 1)  # asked once, then cached
        finally:
            app.nvidia_state, app.run, app.hwmon_gpu_temperature = saved

    def test_window_has_every_tab_mixin(self):
        bases = {b.__name__ for b in app.Window.__mro__}
        for name in ("WidgetsMixin", "ActionsMixin", "DashboardMixin", "PowerMixin",
                     "SmartSwitchMixin", "DisplayMixin", "GraphicsMixin", "RefreshMixin",
                     "FanCardMixin", "ShowFansMixin"):
            self.assertIn(name, bases)
        for method in ("build_dashboard", "build_power", "build_auto", "build_display",
                       "build_graphics", "load_plugins", "act", "show_data"):
            self.assertTrue(callable(getattr(app.Window, method)), method)


if __name__ == "__main__":
    unittest.main()
