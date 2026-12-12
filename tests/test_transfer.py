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
        self.local['most_covered'] = ['expand', 'satellite']
        result = assess(self.original, self.local)
        self.assertEqual(result['status'], 'TIED')
        self.assertIsNone(result['difference_in_second'])

    def test_missing_local_demand_and_changed_cost_are_not_portable(self):
        self.local['options']['satellite']['cost_units'] += 5
        self.assertEqual(assess(self.original, self.local)['status'], 'WITHHELD')
        del self.local['demand']['outer']
        self.assertIn('daily demands', ' '.join(assess(self.original, self.local)['requests']))
