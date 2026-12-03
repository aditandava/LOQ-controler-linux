"""A name that does not exist crashes the window only when its line runs: find them all at once."""
import builtins
import symtable
import unittest
from unittest.mock import MagicMock

from helpers import ROOT
from case_meters import app


def undefined_names(rel):
    """(function, line, name) for every name a function reads that is not defined anywhere."""
    top = symtable.symtable((ROOT / rel).read_text(encoding="utf-8"), rel, "exec")
    known = ({s.get_name() for s in top.get_symbols()
              if s.is_assigned() or s.is_imported() or s.is_namespace()}
             | set(dir(builtins)) | {"__file__", "__name__"})
    found = []

    def walk(table):
        for sym in table.get_symbols():
            if (table.get_type() != "module" and sym.is_global() and sym.is_referenced()
                    and sym.get_name() not in known):
                found.append((table.get_name(), table.get_lineno(), sym.get_name()))
        for child in table.get_children():
            walk(child)

    walk(top)
    return found


class UndefinedNameTests(unittest.TestCase):
    def test_built_programs_use_only_defined_names(self):
        for rel in ("src/loq-center", "src/loq-center-helper", "plugins/rgb/rgb.py"):
            self.assertEqual(undefined_names(rel), [], rel)

    def test_the_dashboard_builds(self):
        """build_dashboard runs from top to bottom with GTK replaced by mocks."""
        fake = MagicMock()
        fake.METER_KINDS = app.DashboardMixin.METER_KINDS
        fake.clickable_card.side_effect = lambda key, box: box
        app.DashboardMixin.build_dashboard(fake)
        self.assertEqual(set(fake.dash_cards), {"cpu_temp", "cpu_use", "memory", "igpu", "dgpu", "vram", "battery", "watts", "fans"})


if __name__ == "__main__":
    unittest.main()
