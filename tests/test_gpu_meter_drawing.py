"""The GPU die and the VRAM matrix: how they react to the reading."""
import unittest
from unittest.mock import MagicMock

from case_meters import app


def view(level=0.5, active=True, clock=3.7):
    v = app.MeterView()
    v.level, v.active, v.clock, v.flow = level, active, clock, clock * 1.2
    return v


def fills(kind, level, active=True):
    cr = MagicMock()
    app.METER_DRAW[kind](cr, *app.METER_SIZE[kind], view(level, active))
    return cr


class GpuMeterTests(unittest.TestCase):
    def test_every_core_has_its_own_turn_to_light_up(self):
        self.assertEqual(sorted(rank for _, _, rank in app.GPU_CORES), list(range(16)))
        self.assertEqual(len(app.GPU_CORES), 16)

    def test_more_load_lights_more_cores(self):
        for kind in ("dgpu", "igpu"):
            low = fills(kind, 0.1).fill.call_count
            self.assertEqual(low, fills(kind, 0.9).fill.call_count)  # one fill per core, always
            bright = [c for c in fills(kind, 0.9).set_source_rgba.call_args_list if c.args[3] > 0.5]
            dim = [c for c in fills(kind, 0.1).set_source_rgba.call_args_list if c.args[3] > 0.5]
            self.assertGreater(len(bright), len(dim), kind)

    def test_the_two_cards_keep_their_own_colours(self):
        def colours(kind):
            return {c.args[:3] for c in fills(kind, 0.8).set_source_rgba.call_args_list}
        self.assertIn(tuple(app.METER_DGPU), colours("dgpu"))
        self.assertNotIn(tuple(app.METER_DGPU), colours("igpu"))
        self.assertIn(tuple(app.METER_IGPU), colours("igpu"))

    def test_no_reading_is_grey_and_still(self):
        for kind in ("dgpu", "igpu", "vram"):
            cr = fills(kind, 1.0, active=False)
            for call in cr.set_source_rgba.call_args_list:
                r, g, b, _ = call.args
                accent = {tuple(app.METER_DGPU), tuple(app.METER_IGPU), tuple(app.METER_VRAM)}
                self.assertNotIn((r, g, b), accent, kind)


class VramMeterTests(unittest.TestCase):
    def test_the_matrix_fills_from_the_bottom(self):
        def lit_cells(level):
            cr = fills("vram", level)
            return len([c for c in cr.set_source_rgba.call_args_list
                        if c.args[:3] != tuple(app.METER_NO_READING) and 0.1 < c.args[3] <= 1.0
                        and c.args[:3] != (0.9, 0.9, 0.9)])
        self.assertLess(lit_cells(0.1), lit_cells(0.5))
        self.assertLess(lit_cells(0.5), lit_cells(0.95))

    def test_an_empty_card_draws_only_quiet_cells(self):
        cr = fills("vram", 1.0, active=False)
        self.assertEqual(cr.fill.call_count, 1)  # all the quiet cells go in one fill

    def test_blinks_are_repeatable_and_in_range(self):
        for number in (0, 1, 31, 17 * 8 + 31 * 8 + 101 * 7):
            self.assertEqual(app.vram_hash(number), app.vram_hash(number))
            self.assertTrue(0.0 <= app.vram_hash(number) < 1.0)

    def test_cells_stay_inside_the_round_window(self):
        far = (app.VRAM_COLS - 1) / 2 * app.VRAM_PITCH + app.VRAM_CELL / 2
        corner = (far ** 2 * 2) ** 0.5
        self.assertGreater(corner, 46)  # the corner cells are cut by the clip, as designed
        self.assertLess(far, 46)        # the middle row and column are never cut


if __name__ == "__main__":
    unittest.main()
