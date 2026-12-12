import copy
import math
import pathlib
import sys
import tempfile
import unittest
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'src'))
from earth_rehearsal.study import InvalidStudy, load, step_counts, validate

ROOT = pathlib.Path(__file__).resolve().parents[1]


class StudyTests(unittest.TestCase):
    def setUp(self):
        self.study = load(ROOT / 'scenarios/box-001.json')

    def test_reject_invalid_quantities_and_units(self):
        for field, bad in [('volume', 0), ('volume', -1), ('initial_mass', -1), ('volume', True), ('volume', math.inf), ('volume', math.nan), ('volume', 10**1000)]:
            with self.subTest(field=field, bad=str(bad)[:30]):
                s = copy.deepcopy(self.study); s[field]['value'] = bad
                with self.assertRaises(InvalidStudy): validate(s)
        self.study['volume']['unit'] = 'litres'
        with self.assertRaisesRegex(InvalidStudy, 'unit m3'): validate(self.study)

    def test_reject_nonfixed_volume_and_negative_forcing(self):
        for key, value in [('inflow', 0.2), ('outflow', 0), ('source', -0.1), ('duration', -1)]:
            s = copy.deepcopy(self.study); s['segments'][0][key]['value'] = value
            with self.subTest(key=key), self.assertRaises(InvalidStudy): validate(s)

    def test_reject_unsupported_fields_and_factor(self):
        for key, value in [('capture_fraction', 1.1), ('source_factor', -0.1), ('settling', 0.5), ('schema_version', True)]:
            s = copy.deepcopy(self.study); s[key] = value
            with self.subTest(key=key), self.assertRaises(InvalidStudy): validate(s)

    def test_reject_budget_before_calculation(self):
        self.study['volume']['value'] = 1
        self.study['segments'][0]['inflow']['value'] = 1000
        self.study['segments'][0]['outflow']['value'] = 1000
        with self.assertRaisesRegex(InvalidStudy, 'step budget'): validate(self.study)

    def test_zero_duration_segment_allowed_but_not_empty_study(self):
        self.study['segments'][0]['duration']['value'] = 0
        validate(self.study)
        self.study['segments'][1]['duration']['value'] = 0
        with self.assertRaisesRegex(InvalidStudy, 'positive'): validate(self.study)

    def test_positive_duration_cannot_disappear_from_time_grid(self):
        self.study['segments'][0]['duration']['value'] = 5e-324
        self.study['segments'][1]['duration']['value'] = 0
        with self.assertRaisesRegex(InvalidStudy, 'time grid cannot advance'):
            validate(self.study)

    def test_boolean_controls_are_not_numbers(self):
        for key, value in [('source_factor', True), ('capture_fraction', False)]:
            s = copy.deepcopy(self.study); s[key] = value
            with self.subTest(key=key), self.assertRaisesRegex(InvalidStudy, key): validate(s)

    def test_step_budget_counts_every_refinement_at_its_boundary(self):
        # V=1 m3 and Q=1 m3/s cap the coarse step at 0.05 s; levels 1+2+4 multiply each count by seven.
        self.study['volume']['value'] = 1
        self.study['segments'][1]['duration']['value'] = 0
        dry = self.study['segments'][0]
        dry['inflow']['value'] = dry['outflow']['value'] = 1
        dry['duration']['value'] = 714.24
        self.assertEqual(step_counts(validate(self.study)), [14285, 0])
        dry['duration']['value'] = 714.26
        with self.assertRaisesRegex(InvalidStudy, 'step budget'): validate(self.study)
        dry['duration']['value'] = .01
        self.assertEqual(step_counts(validate(self.study)), [1, 0])

    def test_time_grid_must_resolve_two_ulps_of_its_absolute_end_time(self):
        # After 65536 s one ulp is 2**-36 s. A single coarse storm step is quartered at the finest level.
        self.study['segments'][0]['duration']['value'] = 65536
        storm = self.study['segments'][1]
        storm['duration']['value'] = 1.4e-10
        validate(self.study)
        storm['duration']['value'] = 1e-10
        with self.assertRaisesRegex(InvalidStudy, 'time grid cannot advance'): validate(self.study)

    def test_nested_json_has_a_useful_bounded_failure(self):
        (ROOT / 'runs').mkdir(exist_ok=True)
        with tempfile.TemporaryDirectory(dir=ROOT / 'runs') as folder:
            path = pathlib.Path(folder) / 'nested.json'
            path.write_text('[' * 20000 + '0' + ']' * 20000)
            with self.assertRaisesRegex(InvalidStudy, 'invalid JSON'):
                load(path)
