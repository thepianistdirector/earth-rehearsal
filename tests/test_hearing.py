"""Portable, offline reader for dated decision snapshots."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
import hearing


def snapshot(day, inflow):
    rows = [dict(id='amount', case='example', kind='financing', metric='loan',
                 available='2016-01-01', value=300, unit='USD', note='</script><script>alert(1)</script>',
                 url='https://example.org/evidence', snapshot_sha256='a' * 64)]
    return {'schema': 'hearing/1', 'evidence': {
        'schema': 'decision-sources/1', 'as_of': day, 'records': rows,
        'records_sha256': hashlib.sha256(json.dumps(rows, sort_keys=True).encode()).hexdigest()},
        'reconciliation': {'example': {'finance': {'paid': None}, 'realized_benefit': None}},
        'separate_exercise': {'scope': 'SYNTHETIC_ONLY', 'inflow_m3': inflow, 'demand_m3': 100,
                              'opening_m3': 0, 'least_unmet': ['repair'], 'options': [
                                  {'id': 'repair', 'spill_m3': 0, 'loss_m3': 0, 'supplied_m3': inflow,
                                   'closing_m3': 0, 'unmet_m3': 100 - inflow, 'prediction_date': '2016-01-01',
                                   'review_date': '2016-02-01', 'corrective_alternative': 'defer'}]}}


class HearingTests(unittest.TestCase):
    def test_offline_safe_and_consistent(self):
        item = snapshot('2016-01-01', 10)
        page = hearing.render([item])
        self.assertIn('Content-Security-Policy', page)
        self.assertNotIn('<script>alert', page)
        self.assertNotIn('<script src=', page)
        self.assertEqual(page, hearing.render([item]))
        for key in ['unmet_m3', 'spill_m3']:
            bad = snapshot('2016-01-01', 10)
            bad['separate_exercise']['options'][0][key] += 2
            with self.assertRaises(ValueError):
                hearing.render([bad])

    def test_reject_unverified_or_incomplete_pairs(self):
        first = snapshot('2016-01-01', 10)
        bad = snapshot('2016-01-02', 10)
        bad['evidence']['records'][0]['kind'] = 'paid'
        for group in ([first, bad], [first, first], [snapshot('2015-12-31', 10)],
                      [first, snapshot('2016-01-02', 20)], []):
            with self.assertRaises(ValueError):
                hearing.render(group)

    def test_no_overwrite(self):
        with tempfile.TemporaryDirectory() as tmp:
            data, target = Path(tmp) / 'data.json', Path(tmp) / 'index.html'
            data.write_text(json.dumps(snapshot('2016-01-01', 10)))
            cmd = [sys.executable, '-I', ROOT / 'tools/hearing.py', '--out', target, str(data)]
            subprocess.run(cmd, check=True, capture_output=True)
            original = target.read_bytes()
            self.assertNotEqual(subprocess.run(cmd, capture_output=True).returncode, 0)
            self.assertEqual(original, target.read_bytes())

    def test_hiding_another_source_or_changing_an_input_is_refused(self):
        for change in ('repeat', 'date', 'hash', 'demand'):
            first, second = snapshot('2016-01-01', 10), snapshot('2016-01-01', 20)
            for item in (first, second):
                evidence = item['evidence']
                if change == 'repeat':
                    evidence['records'] *= 2
                if change == 'date':
                    evidence['as_of'] = '20160101'
                if change == 'hash':
                    evidence['records'][0]['snapshot_sha256'] = 'unknown'
                evidence['records_sha256'] = hashlib.sha256(
                    json.dumps(evidence['records'], sort_keys=True).encode()).hexdigest()
            if change == 'demand':
                second['separate_exercise']['demand_m3'] += 1
                second['separate_exercise']['options'][0]['unmet_m3'] += 1
            with self.subTest(change=change), self.assertRaises(ValueError):
                hearing.render([first, second])
