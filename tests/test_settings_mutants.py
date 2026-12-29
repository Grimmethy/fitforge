import os
import pathlib
import sys
import tempfile
import unittest

# Put the repo root on sys.path so the module imports under `python -I`.
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))

from fitforge.settings import FASTENING_TYPES, EnclosureSettings, load

NUMERIC_FIELDS = ('wall_thickness_mm', 'clearance_mm', 'smoothing_factor', 'printer_bed_size_mm')


class EnclosureSettingsMutantTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmpdir = tmp.name

    def _write(self, text):
        path = os.path.join(self.tmpdir, 'part.enclosure.yaml')
        with open(path, 'w', encoding='utf-8') as handle:
            handle.write(text)
        return path

    def test_integer_values_stored_as_float(self):
        for field in NUMERIC_FIELDS:
            with self.subTest(field=field):
                s = load(self._write(field + ': 1\n'))
                self.assertIsInstance(getattr(s, field), float)
                self.assertEqual(getattr(s, field), 1.0)

    def test_overflowing_integer_raises_value_error_naming_field(self):
        for field in NUMERIC_FIELDS:
            with self.subTest(field=field):
                with self.assertRaises(ValueError) as ctx:
                    load(self._write(field + ': 1' + '0' * 400 + '\n'))
                self.assertIs(type(ctx.exception), ValueError)
                self.assertIn(field, str(ctx.exception))

    def test_boolean_values_rejected_naming_field(self):
        for field in NUMERIC_FIELDS:
            for text in ('true', 'false'):
                with self.subTest(field=field, text=text):
                    with self.assertRaisesRegex(ValueError, field):
                        load(self._write(field + ': ' + text + '\n'))

    def test_non_finite_values_rejected_naming_field(self):
        for field in NUMERIC_FIELDS:
            for text in ('.nan', '.inf', '-.inf'):
                with self.subTest(field=field, text=text):
                    with self.assertRaisesRegex(ValueError, field):
                        load(self._write(field + ': ' + text + '\n'))

    def test_every_fastening_type_loads(self):
        for kind in FASTENING_TYPES:
            with self.subTest(kind=kind):
                s = load(self._write('fastening_type: ' + kind + '\n'))
                self.assertEqual(s.fastening_type, kind)

    def test_unknown_fastening_type_rejected(self):
        with self.assertRaisesRegex(ValueError, 'fastening_type'):
            load(self._write('fastening_type: not-a-type\n'))

    def test_range_boundaries_accepted(self):
        cases = (
            ('wall_thickness_mm: 0.01\n', 'wall_thickness_mm', 0.01),
            ('clearance_mm: 0\n', 'clearance_mm', 0.0),
            ('smoothing_factor: 0.0\n', 'smoothing_factor', 0.0),
            ('smoothing_factor: 1.0\n', 'smoothing_factor', 1.0),
            ('printer_bed_size_mm: 0.5\n', 'printer_bed_size_mm', 0.5),
        )
        for text, field, expected in cases:
            with self.subTest(text=text):
                self.assertEqual(getattr(load(self._write(text)), field), expected)

    def test_just_outside_range_rejected(self):
        cases = (
            ('clearance_mm: -0.001\n', 'clearance_mm'),
            ('smoothing_factor: -0.01\n', 'smoothing_factor'),
            ('smoothing_factor: 1.01\n', 'smoothing_factor'),
            ('printer_bed_size_mm: 0\n', 'printer_bed_size_mm'),
        )
        for text, field in cases:
            with self.subTest(text=text):
                with self.assertRaisesRegex(ValueError, field):
                    load(self._write(text))

    def test_empty_file_yields_defaults(self):
        self.assertEqual(load(self._write('')), EnclosureSettings())

    def test_top_level_list_rejected(self):
        with self.assertRaisesRegex(ValueError, 'mapping'):
            load(self._write('- 1\n- 2\n'))

    def test_unknown_key_named_in_error(self):
        with self.assertRaisesRegex(ValueError, 'bogus_key'):
            load(self._write('bogus_key: 1\n'))


if __name__ == '__main__':
    unittest.main()
