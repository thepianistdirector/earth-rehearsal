"""The reader must see what each dated source can and cannot support."""
from pathlib import Path
import json
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))
from earth_rehearsal import investment as api


class InvestmentTests(unittest.TestCase):
    def test_no_hindsight_or_inferred_payment(self):
        early = api.reconstruct('2016-07-04')
        self.assertNotIn('2025-', json.dumps(early))
        self.assertEqual(len(early['records']), 3)
        self.assertEqual(api.reconstruct('2015-01-01')['records'], [])
        with self.assertRaises(ValueError):
            api.reconstruct('2025-02-29')
        report = api.reconcile('2025-12-08')
        costs = report['casupa']['finance']
        self.assertEqual(costs['planned']['value'], 100_000_000)
        self.assertEqual(costs['financing']['value'], 130_000_000)
        self.assertIsNone(costs['contracted'])
        self.assertIsNone(costs['paid'])
        self.assertIsNone(report['casupa']['realized_benefit'])
        self.assertIsNone(report['paso_severino']['realized_benefit'])
        self.assertIn('perimeter', report['paso_severino']['reported_outputs'])

    def test_forecasts_and_conflicting_scopes(self):
        report = api.reconcile('2026-12-11')
        self.assertEqual(report['casupa']['capacity_status'], 'REVIEW_REQUIRED')
        self.assertEqual(api.reconcile('2025-12-08')['casupa']['capacity_status'], 'FORECAST_ONLY')
        for row in api.reconstruct('2026-12-11')['records']:
            self.assertTrue(row['url'].startswith('https://www.'))
            self.assertRegex(row['snapshot_sha256'], r'^[a-f0-9]{64}$')
        for key, wrong in [('caf-loan', 'paid'), ('capacity', 'observed')]:
            review = api.check_claim('2025-12-08', key, wrong)
            self.assertFalse(review['accepted'])
            self.assertTrue(api.check_claim('2025-12-08', key, review['supported'])['accepted'])
        with self.assertRaises(ValueError):
            api.check_claim('2016-07-04', 'caf-loan', 'financing')

    def test_synthetic_flip_tie_and_custody(self):
        for x, expected in [(40, ['repair']), (75, ['repair', 'expand']), (120, ['expand'])]:
            result = api.compare(x)
            self.assertEqual(result['least_unmet'], expected)
            for option in result['options']:
                self.assertEqual(20 + x, sum(option[k] for k in
                    ('spill_m3', 'loss_m3', 'supplied_m3', 'closing_m3')))
                self.assertEqual(option['unmet_m3'] + option['supplied_m3'], 100)
                self.assertLess(option['prediction_date'], option['review_date'])
                self.assertNotEqual(option['id'], option['corrective_alternative'])
        for x in (-1, True, 1001, float('nan')):
            with self.assertRaises(ValueError):
                api.compare(x)

    def test_cli_matches_callable(self):
        run = subprocess.run([sys.executable, '-I', ROOT / 'earth.py', 'decision',
                              '--as-of', '2025-12-08', '--inflow-m3', '40'],
                             capture_output=True, text=True, check=True)
        self.assertEqual(json.loads(run.stdout), api.hearing('2025-12-08', 40))

    def test_early_hearing_contains_no_later_annotation(self):
        early = json.dumps(api.hearing('2015-08-10', 40)).lower()
        for token in ('perimeter', 'fencing', '2016-04-01', 'caf-loan', 'bidders'):
            self.assertNotIn(token, early)
        self.assertIn('perimeter', api.reconcile('2016-04-01')['paso_severino']['chronology'])

    def test_refuse_ambiguous_cost_stage_in_either_order(self):
        from unittest.mock import patch
        rows = api.reconstruct('2016-07-04')['records']
        revised = dict(rows[-1], id='revision', value=99)
        for records in (rows + [revised], [revised] + rows):
            with patch.object(api, 'reconstruct', return_value={'records': records}):
                with self.assertRaisesRegex(ValueError, 'multiple planned'):
                    api.reconcile('2016-07-04')

    def test_redirected_json_and_help(self):
        import os
        run = subprocess.run([sys.executable, ROOT / 'earth.py', 'decision'],
                             env=dict(os.environ, PYTHONIOENCODING='cp1252'),
                             capture_output=True, check=True)
        self.assertEqual(json.loads(run.stdout.decode('utf-8')), api.hearing(api.CUTOFF, 40))
        help_text = subprocess.check_output([sys.executable, '-I', ROOT / 'earth.py', '--help'])
        self.assertIn(b'decision', help_text)
