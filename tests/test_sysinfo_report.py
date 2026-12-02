"""The whole report and its text."""
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from case_sysinfo import app


class ReportTests(unittest.TestCase):
    def test_a_machine_with_nothing_readable_gives_an_empty_report(self):
        empty = tempfile.mkdtemp()
        with patch.object(app, "SYS", Path(empty)), patch.object(app, "PROC", Path(empty)), \
                patch.object(app, "OS_RELEASE", Path(empty) / "none"), patch.object(app, "log"):
            report = app.system_report()
        self.assertIsInstance(report, list)

    def test_a_failing_section_is_skipped_not_fatal(self):
        with patch.object(app, "dmi_rows", side_effect=RuntimeError("boom")), \
                patch.object(app, "os_rows", return_value=[("System", "Arch Linux")]), \
                patch.object(app, "log") as log:
            titles = [title for title, _ in app.system_report()]
        self.assertIn("Software", titles)
        self.assertNotIn("Machine", titles)
        self.assertIn("boom", log.call_args.args[0])

    def test_report_text(self):
        text = app.report_text([("Machine", [("Model", "LOQ 15IAX9"), ("  Driver", "i915")])])
        self.assertEqual(text, "== Machine ==\nModel: LOQ 15IAX9\nDriver: i915\n")

    def test_memory_module_rows_and_makers(self):
        rows = app.module_rows([
            {"slot": "DIMM A", "size_mb": 16384, "form": "SODIMM", "type": "DDR5", "speed": 5600,
             "configured_speed": 5200, "manufacturer": "80CE", "part": "M425R2GA3BB0"},
            {"slot": "DIMM B", "size_mb": 0}])
        self.assertEqual(rows[0], ("DIMM A", "16 GB DDR5 SODIMM · 5200 MT/s · Samsung (80CE) · M425R2GA3BB0"))
        self.assertEqual(rows[1], ("DIMM B", "Empty"))
        self.assertEqual(app.jedec_name("Micron Technology"), "Micron Technology")
        self.assertIsNone(app.jedec_name(None))

    def test_memory_modules_asks_the_helper_and_checks_the_answer(self):
        with patch.object(app, "helper", return_value='[{"slot": "A", "size_mb": 8192, "type": "DDR4"}]') as call:
            self.assertEqual(app.memory_modules()[0][1], "8 GB DDR4")
        call.assert_called_once_with("read", "memory", timeout=60)
        for bad in ("not json", "[]", "{}"):
            with patch.object(app, "helper", return_value=bad):
                with self.assertRaises(app.ActionError):
                    app.memory_modules()

    def test_nvidia_memory(self):
        with patch.object(app, "run", return_value=(0, "NVIDIA GeForce RTX 3050 Ti Laptop GPU, 4096, 550.54", "")):
            rows = dict(app.nvidia_memory())
        self.assertEqual(rows["  Video memory (VRAM)"], "4.0 GB")
        with patch.object(app, "run", return_value=(127, "", "nvidia-smi is not installed")):
            with self.assertRaises(app.ActionError):
                app.nvidia_memory()


if __name__ == "__main__":
    unittest.main()
