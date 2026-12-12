"""Synthetic aggregate access is an accounting question only."""
from pathlib import Path
import json
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))
from earth_rehearsal.regional_access import compare


class AccessTests(unittest.TestCase):
    def test_capacity_can_be_idle_despite_unmet_demand(self):
        study = compare(40, 30)
        self.assertEqual(study['most_covered'], ['satellite'])
        expanded = study['options']['expand']
        self.assertEqual(expanded['unused_slots'], 20)
        self.assertEqual(expanded['uncovered'], 40)
        self.assertEqual(expanded['by_region']['outer'], 0)
        self.assertEqual(study['options']['satellite']['uncovered'], 20)

    def test_what_changes_the_result(self):
        self.assertEqual(compare(5, 30)['most_covered'], ['expand'])
        self.assertEqual(compare(15, 30)['most_covered'], ['expand', 'satellite'])
        self.assertEqual(compare(40, 42)['most_covered'], ['expand', 'satellite'])
        for outer in (0, 5, 20, 120):
            for option in compare(outer, 42)['options'].values():
                self.assertEqual(option['covered'] + option['uncovered'], 80 + outer)
                self.assertEqual(option['unused_slots'] + option['covered'], option['slots'])
                self.assertEqual(sum(option['by_region'].values()), option['covered'])
                self.assertLess(option['prediction_date'], option['review_date'])
                self.assertTrue(option['corrective_alternative'])
                self.assertGreaterEqual(option['cost_units'], 0)

    def test_refuse_outside_synthetic_support(self):
        for value in (None, True, -1, 121, 2.1, ['identifier']):
            with self.assertRaises(ValueError):
                compare(value, 30)
        with self.assertRaises(ValueError):
            compare(5, 60)

    def test_cli(self):
        result = subprocess.run([sys.executable, '-I', ROOT / 'tools/access.py',
                                 '--outer-demand', '40', '--minutes', '30'],
                                text=True, capture_output=True, check=True)
        self.assertEqual(json.loads(result.stdout), compare(40, 30))
