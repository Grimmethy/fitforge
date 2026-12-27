import os
import tempfile
import unittest

from fitforge.settings import EnclosureSettings, load


class EnclosureSettingsTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmpdir = tmp.name

    def _write(self, text):
        path = os.path.join(self.tmpdir, "part.enclosure.yaml")
        with open(path, "w", encoding="utf-8") as handle:
            handle.write(text)
        return path

    def test_defaults(self):
        s = EnclosureSettings()
        self.assertEqual(s.wall_thickness_mm, 2.0)
        self.assertEqual(s.clearance_mm, 1.5)
        self.assertEqual(s.material, "PLA")
        self.assertEqual(s.smoothing_factor, 0.5)
        self.assertEqual(s.fastening_type, "screw")
        self.assertEqual(s.printer_bed_size_mm, 220.0)

    def test_load_full_file(self):
        path = self._write(
            "wall_thickness_mm: 3.0\n"
            "clearance_mm: 0.5\n"
            "material: PETG\n"
            "smoothing_factor: 0.25\n"
            "fastening_type: snap\n"
            "printer_bed_size_mm: 256\n"
        )
        s = load(path)
        self.assertEqual(
            s, EnclosureSettings(3.0, 0.5, "PETG", 0.25, "snap", 256.0)
        )

    def test_load_partial_file_fills_defaults(self):
        s = load(self._write("material: ASA\n"))
        self.assertEqual(s.material, "ASA")
        self.assertEqual(s.wall_thickness_mm, 2.0)
        self.assertEqual(s.fastening_type, "screw")

    def test_empty_file_loads_defaults(self):
        self.assertEqual(load(self._write("")), EnclosureSettings())

    def test_invalid_fastening_type_names_field(self):
        path = self._write("fastening_type: bolt\n")
        with self.assertRaisesRegex(ValueError, "fastening_type"):
            load(path)

    def test_non_numeric_wall_thickness_rejected(self):
        path = self._write("wall_thickness_mm: thick\n")
        with self.assertRaisesRegex(ValueError, "wall_thickness_mm"):
            load(path)

    def test_negative_wall_thickness_rejected(self):
        path = self._write("wall_thickness_mm: -1\n")
        with self.assertRaisesRegex(ValueError, "wall_thickness_mm"):
            load(path)

    def test_smoothing_factor_out_of_range_rejected(self):
        path = self._write("smoothing_factor: 1.5\n")
        with self.assertRaisesRegex(ValueError, "smoothing_factor"):
            load(path)

    def test_unknown_key_rejected(self):
        path = self._write("wall_thicknes_mm: 2.0\n")
        with self.assertRaisesRegex(ValueError, "wall_thicknes_mm"):
            load(path)

    def test_top_level_list_rejected(self):
        path = self._write("- wall_thickness_mm\n- clearance_mm\n")
        with self.assertRaises(ValueError):
            load(path)

    def test_boolean_clearance_rejected(self):
        path = self._write("clearance_mm: true\n")
        with self.assertRaisesRegex(ValueError, "clearance_mm"):
            load(path)

    def test_nan_wall_thickness_rejected(self):
        path = self._write("wall_thickness_mm: .nan\n")
        with self.assertRaisesRegex(ValueError, "wall_thickness_mm"):
            load(path)

    def test_infinite_printer_bed_size_rejected(self):
        path = self._write("printer_bed_size_mm: .inf\n")
        with self.assertRaisesRegex(ValueError, "printer_bed_size_mm"):
            load(path)

    def test_nan_clearance_rejected(self):
        path = self._write("clearance_mm: .nan\n")
        with self.assertRaisesRegex(ValueError, "clearance_mm"):
            load(path)

    def test_nan_smoothing_factor_rejected(self):
        path = self._write("smoothing_factor: .nan\n")
        with self.assertRaisesRegex(ValueError, "smoothing_factor"):
            load(path)

    def test_huge_integer_clearance_rejected(self):
        path = self._write("clearance_mm: " + "9" * 400 + "\n")
        with self.assertRaisesRegex(ValueError, "clearance_mm"):
            load(path)


if __name__ == "__main__":
    unittest.main()
