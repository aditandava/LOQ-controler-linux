"""Light and dark shades of the theme colours."""
import colorsys
import re
import unittest
from pathlib import Path

from case_hyde_sync import HydeSyncCase
from case_rgb import rgb


class HydeToneTests(HydeSyncCase):
    def test_light_and_dark_pick_the_brighter_and_deeper_shade(self):
        # The template renders both; HyDE's light mode swaps which one is brighter.
        for main, alt in (("#E0C0C0", "#704040"), ("#704040", "#E0C0C0")):
            rgb.THEME_FILE.write_text("".join(
                f"@define-color loq_rgb{i} {main};\n@define-color loq_rgb{i}_alt {alt};\n"
                for i in range(1, 5)))
            self.assertEqual(rgb.hyde_colors("light"), ["#E0C0C0"] * 4)
            self.assertEqual(rgb.hyde_colors("dark"), ["#B20909"] * 4)

    def test_dark_turns_pale_colours_into_rich_ones(self):
        pale = ("#F2C4D6", "#C4F2D0", "#C4D4F2", "#E4C4F2")  # whitish pink, green, blue, violet
        self.write_theme(pale)
        self.assertEqual(rgb.hyde_colors("light"), list(pale))  # normal sync is unchanged
        for before, after in zip(pale, rgb.hyde_colors("dark")):
            was = colorsys.rgb_to_hsv(*(v / 255 for v in rgb.hex_to_rgb(before)))
            now = colorsys.rgb_to_hsv(*(v / 255 for v in rgb.hex_to_rgb(after)))
            self.assertAlmostEqual(now[0], was[0], delta=0.01)  # same hue
            self.assertGreater(now[1], 0.9)
            self.assertLess(now[2], 0.72)

    def test_dark_keeps_grey_themes_grey(self):
        self.write_theme(("#C8C8C8",) * 4)
        self.assertEqual(rgb.hyde_colors("dark"), ["#6E6E6E"] * 4)

    def test_dark_deepens_colours_when_there_is_only_one_shade(self):
        self.write_theme(("#C86432",) * 4)
        self.assertEqual(rgb.hyde_colors("light"), ["#C86432"] * 4)
        self.assertEqual(rgb.hyde_colors("dark"), ["#B24109"] * 4)

    def test_shades_from_the_hyde_cache(self):
        (self.tmp / "hyde" / "wallbash").mkdir(parents=True)
        (self.tmp / "hyde" / "wallbash" / "shell-colors").write_text("".join(
            f'wallbash_{g}xa3="302010"\nwallbash_{g}xa7="D0C0B0"\n' for g in range(1, 5)))
        self.assertEqual(rgb.hyde_colors("light"), ["#D0C0B0"] * 4)
        self.assertEqual(rgb.hyde_colors("dark"), ["#B25E09"] * 4)

    def test_template_writes_both_shades(self):
        template = (Path(__file__).resolve().parent.parent / "assets" / "loq-center.dcol").read_text()
        rendered = template.replace("xa3>", "xa3>111111").replace("xa7>", "xa7>EEEEEE")
        rendered = re.sub(r"#<wallbash_\wxa[37]>", "#", rendered)
        rgb.THEME_FILE.write_text(rendered)
        self.assertEqual(rgb.hyde_colors("light"), ["#EEEEEE"] * 4)
        self.assertEqual(rgb.hyde_colors("dark"), ["#111111"] * 4)


if __name__ == "__main__":
    unittest.main()
