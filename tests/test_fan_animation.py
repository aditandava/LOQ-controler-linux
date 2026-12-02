"""The animated fans."""
import math
import unittest
from unittest.mock import MagicMock

from case_meters import app


class FanAnimationTests(unittest.TestCase):
    def test_fan_draws_at_every_speed_with_valid_colours(self):
        from unittest.mock import patch
        with patch.object(app, "draw_hub"):  # the hub needs real cairo gradients
            for level in (0.0, 0.04, 0.2, 0.5, 0.9, 1.0):
                for active in (True, False):
                    for mirror in (False, True):
                        cr = MagicMock()
                        app.draw_fan_rotor(cr, 160, 160, 1.3, 2.1, level, active, mirror, 0.37)
                        saves = [c for c in cr.method_calls if c[0] == "save"]
                        restores = [c for c in cr.method_calls if c[0] == "restore"]
                        self.assertEqual(len(saves), len(restores), f"level {level}")
                        for call in cr.set_source_rgba.call_args_list:
                            for part in call.args:
                                self.assertTrue(-1e-9 <= part <= 1 + 1e-9, (level, call.args))

    def test_effects_grow_with_speed(self):
        def curves(level):
            cr = MagicMock()
            app.draw_blades(cr, 0.5, (1, 1, 1), level)
            return len(cr.curve_to.call_args_list)
        self.assertEqual(curves(0.0), app.FAN_BLADES)       # a stopped fan: just the blades
        self.assertEqual(curves(1.0), app.FAN_BLADES * 4)   # a fast fan: blades and three ghosts
        baked = MagicMock()
        app.draw_blades(baked, 0.0, (1, 1, 1), 1.0, baked=True)
        self.assertEqual(len(baked.curve_to.call_args_list), app.FAN_BLADES * 7)  # six ghosts when baked
        tint = (1, 1, 1)
        for name, call in (("blur disc", lambda cr, lv: app.draw_blur_disc(cr, tint, lv)),
                           ("comets", lambda cr, lv: app.draw_comets(cr, 1.0, tint, lv)),
                           ("airflow", lambda cr, lv: app.draw_airflow(cr, 0.3, tint, lv))):
            quiet, busy = MagicMock(), MagicMock()
            call(quiet, 0.0)
            call(busy, 1.0)
            self.assertEqual(len(quiet.method_calls), 0, name)
            self.assertGreater(len(busy.method_calls), 0, name)

    def test_wheel_redraws_slowly_but_keeps_turning(self):
        ui = MagicMock()
        wheel = app.FanWheel(ui)
        wheel.set_rpm(app.FAN_RPM_FULL)
        for _ in range(240):  # four seconds at 60 steps a second
            wheel.step(1 / 60)
        draws = wheel.area.queue_draw.call_count
        self.assertTrue(70 <= draws <= 90, draws)  # about 20 a second, not 60
        self.assertGreater(wheel.angle, 0)
        self.assertGreater(wheel.flow, 0)
        # one drawn picture never turns the blades more than half the gap between two blades
        per_picture = app.spin_rate_for(1.0) * 2 * math.pi / app.FAN_FPS
        self.assertLess(per_picture, 2 * math.pi / app.FAN_BLADES / 2)

    def test_slow_computer_gets_fewer_pictures_and_never_backwards_blades(self):
        ui = MagicMock()
        wheel = app.FanWheel(ui)
        wheel.set_rpm(app.FAN_RPM_FULL)
        wheel.level = wheel.target = 1.0
        wheel.cost = 0.2  # every picture takes 200 ms: far too slow for 20 a second
        for _ in range(240):
            before = wheel.angle
            wheel.step(1 / 60)
            moved = (wheel.angle - before) % (2 * math.pi)
            self.assertLess(moved, 2 * math.pi / app.FAN_BLADES / 2)
        draws = wheel.area.queue_draw.call_count
        self.assertTrue(40 <= draws <= 52, draws)  # held at 12 a second, not 4: it must not look hung
        self.assertGreater(wheel.angle, 0)

    def test_layers_are_baked_once_and_only_turned_per_picture(self):
        cr = MagicMock()
        calls = []
        orig_new = app.new_layer
        for level in (0.0, 0.01, 0.5, 0.52, 1.0):
            self.assertEqual(app.layer_level(level) * app.FAN_LAYER_STEPS % 1, 0.0)
        self.assertEqual(app.layer_level(0.5), app.layer_level(0.51))
        parts = tuple(MagicMock() for _ in range(5))
        app.paint_fan(cr, parts, 160, 160, 1.0, 1.0, 0.3, 0.8, True, False)
        self.assertEqual(len(cr.rotate.call_args_list), 3)  # blades, comets, airflow
        # a frame never builds a path for a blade
        self.assertEqual(len(cr.curve_to.call_args_list), 0)
        mirrored = MagicMock()
        app.paint_fan(mirrored, parts, 160, 160, 1.0, 1.0, 0.3, 0.8, True, True)
        turns = [c.args[0] for c in cr.rotate.call_args_list]
        flipped = [c.args[0] for c in mirrored.rotate.call_args_list]
        self.assertEqual(flipped, [-t for t in turns])

    def test_pictures_come_at_an_even_rhythm(self):
        wheel = app.FanWheel(MagicMock())
        wheel.set_rpm(app.FAN_RPM_FULL)
        wheel.level = wheel.target = 1.0
        times, now = [], 0.0
        wheel.area.queue_draw.side_effect = lambda: times.append(now)
        for _ in range(240):
            now += 1 / 60
            wheel.step(1 / 60)
        gaps = [b - a for a, b in zip(times, times[1:])]
        self.assertLess(max(gaps) - min(gaps), 1 / 60 + 1e-6)  # one tick of play, not 3 then 4 ticks

    def test_a_speed_change_never_draws_layers_inside_a_picture(self):
        from unittest.mock import patch
        ui = MagicMock()
        wheel = app.FanWheel(ui)
        area = wheel.area
        area.get_allocated_width.return_value = area.get_allocated_height.return_value = 160
        area.get_scale_factor.return_value = 1
        with patch.object(app, "bake_housing", return_value="house"), \
                patch.object(app, "bake_rotor", return_value=("a", "b", "c", "d")) as whole, \
                patch.object(app, "bake_rotor_steps", side_effect=lambda *a: iter("wxyz")), \
                patch.object(app, "paint_fan"):
            wheel.set_rpm(1000)
            wheel.level = wheel.target = app.fan_level(1000)
            wheel.paint(area, MagicMock())
            self.assertEqual(whole.call_count, 1)  # the very first picture has to draw them
            ui.GLib.idle_add.reset_mock()
            wheel.level = wheel.target = wheel.rotor_level + 0.01  # a reading that wobbles
            wheel.paint(area, MagicMock())
            ui.GLib.idle_add.assert_not_called()
            wheel.set_rpm(app.FAN_RPM_FULL)
            wheel.level = wheel.target = 1.0
            wheel.paint(area, MagicMock())
            self.assertEqual(whole.call_count, 1)  # no drawing of layers inside the picture
            self.assertEqual(ui.GLib.idle_add.call_count, 1)
            self.assertEqual(wheel.rotor, ("a", "b", "c", "d"))  # old layers keep turning meanwhile
            steps = 0
            while wheel.rebuild_step():
                steps += 1
            self.assertEqual(steps, 4)  # one layer at a time
            self.assertEqual(wheel.rotor, ("w", "x", "y", "z"))
            self.assertEqual(wheel.rotor_level, 1.0)
            wheel.paint(area, MagicMock())
            self.assertEqual(ui.GLib.idle_add.call_count, 1)  # settled: nothing more to draw


if __name__ == "__main__":
    unittest.main()
