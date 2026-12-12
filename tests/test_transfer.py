"""Two regions with distinct needs cannot simply inherit a ranking."""
import json
from pathlib import Path
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))
from earth_rehearsal.transfer import assess

DATA = ROOT / 'scenarios' / 'transfer'


class TransferTests(unittest.TestCase):
    def setUp(self):
        self.original = json.loads((DATA / 'first.json').read_bytes())
        self.local = json.loads((DATA / 'second.json').read_bytes())

    def test_same_option_set_new_winner_and_local_tradeoff(self):
        result = assess(self.original, self.local)
        self.assertEqual(result['status'], 'REVERSED')
        self.assertEqual(result['first'], ['expand'])
        self.assertEqual(result['second'], ['satellite'])
        self.assertEqual(result['difference_in_second'], {'city': -15, 'outer': 35,
                                                         'total': 20, 'cost_units': 20})
        self.assertEqual(result['changed_inputs'], ['outer demand'])
        self.assertEqual(result['checks']['second']['satellite']['alternative'], 'expand')
        run = subprocess.run([sys.executable, '-I', ROOT / 'tools/transfer.py',
                              DATA / 'first.json', DATA / 'second.json'], capture_output=True, check=True)
        self.assertEqual(json.loads(run.stdout), result)

    def test_mismatches_withhold_ranking_and_require_local_evidence(self):
        for field, value in [('units', 'slots per month'), ('minutes', 45),
                             ('travel_minutes', {}), ('outcome_evidence', 'clinical claim')]:
            result = assess(self.original, dict(self.local, **{field: value}))
            self.assertEqual(result['status'], 'WITHHELD')
            self.assertTrue(result['requests'])
            self.assertIsNone(result['second'])
            self.assertIsNone(result['difference_in_second'])

    def test_dishonest_or_incomplete_record(self):
        self.local['most_covered'] = ['expand']
        with self.assertRaises(ValueError):
            assess(self.original, self.local)
        self.local['most_covered'] = ['satellite']
        self.local['options']['satellite']['by_region']['outer'] += 1
        with self.assertRaises(ValueError):
            assess(self.original, self.local)

    def test_tie_remains_visible(self):
        self.local['demand']['outer'] = 15
        for name, row in self.local['options'].items():
            if name == 'satellite':
                row['covered'], row['unused_slots'], row['by_region']['outer'] = 80, 20, 15
            row['uncovered'] = 95 - row['covered']
        self.local['most_covered'] = ['satellite', 'expand']
        result = assess(self.original, self.local)
        self.assertEqual(result['status'], 'TIED')
        self.assertIsNone(result['difference_in_second'])

    def test_missing_local_demand_and_changed_cost_are_not_portable(self):
        self.local['options']['satellite']['cost_units'] += 5
        self.assertEqual(assess(self.original, self.local)['status'], 'WITHHELD')
        del self.local['demand']['outer']
        self.assertIn('daily demands', ' '.join(assess(self.original, self.local)['requests']))

    def test_shared_mutation_cannot_redefine_version_one(self):
        from copy import deepcopy
        for field, value in [('cost_units', 1), ('prediction_date', '2026-11-01'),
                             ('review_if', 'other trigger'), ('corrective_alternative', 'defer')]:
            reports = deepcopy([self.original, self.local])
            for report in reports:
                report['options']['satellite'][field] = value
            with self.subTest(field=field):
                self.assertEqual(assess(*reports)['status'], 'WITHHELD')
        self.original['scope'] = self.local['scope'] = 'A different claim'
        self.assertEqual(assess(self.original, self.local)['status'], 'WITHHELD')

    def test_examples_match_access_model_when_installed(self):
        import importlib.util
        if importlib.util.find_spec('earth_rehearsal.regional_access') is None:
            self.skipTest('regional access model is not installed')
        from earth_rehearsal.regional_access import compare
        self.assertEqual(self.original, compare(10, 30))
        self.assertEqual(self.local, compare(40, 30))

    def test_ranking_must_be_a_list_of_unique_option_names(self):
        import tempfile
        for value in ({'satellite': False}, 'satellite', ['satellite', 'satellite'],
                      ['satellite', None], [['satellite']], [], None):
            with self.subTest(value=value), self.assertRaises(ValueError):
                assess(self.original, dict(self.local, most_covered=value))
        missing = self.local.copy()
        del missing['most_covered']
        with self.assertRaises(ValueError):
            assess(self.original, missing)
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / 'receiving.json'
            path.write_text(json.dumps(dict(self.local, most_covered={'satellite': False})))
            run = subprocess.run([sys.executable, '-I', ROOT / 'tools/transfer.py',
                                  DATA / 'first.json', path], capture_output=True)
            self.assertEqual(run.returncode, 2)
            self.assertEqual(run.stdout, b'')
            self.assertIn(b'ranking', run.stderr)

    def test_coverage_is_defined_for_exactly_two_regions(self):
        import tempfile
        row = self.local['options']['satellite']
        clean = row['by_region']
        for invalid in (dict(clean, third=1), dict(clean, third=0), {'city': 65}, ['city', 'outer']):
            row['by_region'] = invalid
            with self.subTest(invalid=invalid), self.assertRaisesRegex(ValueError, 'regions'):
                assess(self.original, self.local)
        row['by_region'] = dict(clean, third=1)
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / 'receiving.json'
            path.write_text(json.dumps(self.local), encoding='utf-8')
            run = subprocess.run([sys.executable, '-I', ROOT / 'tools/transfer.py',
                                  DATA / 'first.json', path], capture_output=True)
            self.assertEqual(run.returncode, 2)
            self.assertEqual(run.stdout, b'')
            self.assertIn(b'regions', run.stderr)
