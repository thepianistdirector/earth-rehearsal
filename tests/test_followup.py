"""Cost and service follow-up, including the evidence we still lack."""
import json
from pathlib import Path
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))
from earth_rehearsal.followup import audit

CASE = ROOT / 'scenarios' / 'fictional-followup.json'


class FollowupTests(unittest.TestCase):
    def setUp(self):
        self.case = json.loads(CASE.read_bytes())

    def test_loan_and_partial_payment_are_not_final_cost(self):
        early = audit(self.case, '2026-12-11')
        self.assertEqual(early['costs']['financing'], 130)
        self.assertIsNone(early['costs']['paid'])
        self.assertIsNone(early['paid_minus_plan'])
        self.assertEqual(early['status'], 'PENDING')
        partial = audit(self.case, '2026-12-12')
        self.assertEqual(partial['costs']['paid'], 60)
        self.assertIsNone(partial['paid_minus_plan'])
        self.assertNotIn('settlement', partial['sources'])
        self.assertNotIn('verification', partial['sources'])

    def test_miss_has_remedy_but_no_inferred_benefit(self):
        result = audit(self.case, '2026-12-15')
        self.assertEqual(result['costs'], {'planned': 100, 'financing': 130,
                                           'contracted': 105, 'paid': 108})
        self.assertEqual(result['paid_minus_plan'], 8)
        self.assertEqual(result['status'], 'REOPEN')
        self.assertEqual(result['observed_minus_prediction'], [3, 7])
        self.assertEqual(result['alternative']['estimate'], 22)
        self.assertIsNone(result['realized_benefit'])
        run = subprocess.run([sys.executable, '-I', ROOT / 'tools/followup.py', CASE,
                              '--as-of', '2026-12-15'], capture_output=True, check=True)
        self.assertEqual(json.loads(run.stdout), result)

    def test_unknowns_stay_open(self):
        self.case['observation']['region'] = 'neighbor'
        self.case['costs'][-1]['basis'] = 'other-year'
        result = audit(self.case, '2026-12-15')
        self.assertIsNone(result['paid_minus_plan'])
        self.assertIsNone(result['costs']['paid'])
        self.assertEqual(result['status'], 'UNMATCHED')
        self.assertIsNone(result['observed_minus_prediction'])
        self.assertEqual(len(result['gaps']), 2)
        self.assertIsNone(result['alternative'])
        self.case['observation'] = None
        self.assertEqual(audit(self.case, '2026-12-15')['status'], 'MISSING')

    def test_uncertainty_and_duplicate_receipt(self):
        self.case['observation']['interval'] = [52, 61]
        self.assertEqual(audit(self.case, '2026-12-15')['status'], 'INDETERMINATE')
        self.case['observation']['interval'] = [34, 55]
        self.assertEqual(audit(self.case, '2026-12-15')['status'], 'WITHIN_TARGET')
        for key, value in [('amount', True), ('amount', -1), ('source', 'deposit')]:
            problem = json.loads(CASE.read_bytes())
            problem['costs'][-1][key] = value
            with self.assertRaises(ValueError):
                audit(problem, '2026-12-15')

    def test_future_edits_do_not_change_the_early_report_and_no_hidden_fields_pass(self):
        early = audit(self.case, '2026-12-11')
        self.case['observation']['interval'] = [0, 1]
        self.case['costs'][-1]['amount'] = 999
        self.assertEqual(audit(self.case, '2026-12-11'), early)
        self.case['prediction']['future_result'] = 3
        with self.assertRaises(ValueError):
            audit(self.case, '2026-12-11')

    def test_same_day_payments_do_not_imply_an_order(self):
        self.case['costs'][-2]['available'] = '2026-12-15'
        for _ in range(2):
            result = audit(self.case, '2026-12-15')
            self.assertEqual(result['costs']['paid'], 108)
            self.assertFalse(result['final_receipt'])
            self.assertIsNone(result['paid_minus_plan'])
            self.assertTrue(any('order' in gap for gap in result['gaps']))
            self.case['costs'].reverse()

    def test_unmatched_evidence_must_still_have_valid_bounds(self):
        for interval in ([], [62, 58], [4], [True, 10], [1, 2, 3]):
            self.case['observation'].update(region='neighbor', interval=interval)
            with self.subTest(interval=interval), self.assertRaises(ValueError):
                audit(self.case, '2026-12-15')

    def test_evidence_and_input_are_independent_snapshots(self):
        result = audit(self.case, '2026-12-15')
        original = json.dumps(result, sort_keys=True)
        self.case['observation']['interval'][0] = 0
        self.case['alternative']['items'][0]['quantity'] += 1
        self.case['costs'][-1]['amount'] += 1
        self.assertEqual(json.dumps(result, sort_keys=True), original)
        self.assertNotEqual(audit(self.case, '2026-12-15')['inputs_sha256'], result['inputs_sha256'])

        case = json.loads(CASE.read_bytes())
        revised = audit(case, '2026-12-15')
        revised['sources']['verification']['interval'][1] = 99
        revised['alternative']['items'][0]['price'] = 0
        self.assertEqual(case, json.loads(CASE.read_bytes()))
        self.assertEqual(audit(case, '2026-12-15'), result)
