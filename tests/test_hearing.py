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

    def test_immutable_history_in_either_input_order(self):
        first = snapshot('2016-01-01', 10)
        for mode in ('rewrite', 'drop', 'backfill'):
            later = snapshot('2016-01-02', 10)
            table = later['evidence']
            rows = table['records']
            if mode == 'drop':
                rows.clear()
            elif mode == 'rewrite':
                rows[0]['value'] += 1
            else:
                rows.append(dict(rows[0], id='undisclosed'))
            table['records_sha256'] = hashlib.sha256(json.dumps(rows, sort_keys=True).encode()).hexdigest()
            for pair in ([first, later], [later, first]):
                with self.subTest(mode=mode), self.assertRaises(ValueError):
                    hearing.render(pair)

    def test_no_extra_data_in_portable_html(self):
        item = snapshot('2016-01-01', 10)
        table = item['evidence']
        study = item['separate_exercise']
        for obj in (table, table['records'][0], study, study['options'][0]):
            obj['unrelated'] = 'PRIVATE_SENTINEL'
            table['records_sha256'] = hashlib.sha256(json.dumps(table['records'], sort_keys=True).encode()).hexdigest()
            with self.assertRaises(ValueError):
                hearing.render([item])
            del obj['unrelated']
        item['reconciliation']['private'] = 'PRIVATE_SENTINEL'
        self.assertNotIn('PRIVATE_SENTINEL', hearing.render([item]))

    def test_render_from_extracted_source(self):
        import shutil
        import tarfile
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            staging = root / 'source'
            # No calibration data or local run directories are needed for this tool.
            for name in ('tools', 'src', 'docs'):
                shutil.copytree(ROOT / name, staging / name,
                                ignore=shutil.ignore_patterns('__pycache__'))
            for path in ROOT.iterdir():
                if path.is_file() and (path.suffix in ('.md', '.py') or
                                      path.name in ('.gitignore', 'LICENSE', 'NOTICE')):
                    shutil.copy(path, staging)
            archive = root / 'source.tar.gz'
            subprocess.run([sys.executable, '-I', 'tools/package_release.py', '--out', archive],
                           cwd=staging, check=True, capture_output=True)
            with tarfile.open(archive) as package:
                package.extractall(root / 'isolated', filter='data')
            source = next((root / 'isolated').iterdir())
            self.assertTrue((source / 'tools/hearing.html').is_file())
            data = root / 'case.json'
            data.write_text(json.dumps(snapshot('2016-01-01', 10)), encoding='utf-8')
            subprocess.run([sys.executable, '-I', 'tools/hearing.py', data, '--out', 'view.html'],
                           cwd=source, capture_output=True, check=True)
            self.assertIn('Investment hearing', (source / 'view.html').read_text(encoding='utf-8'))

    def test_reader_has_no_hardcoded_future_record(self):
        self.assertNotIn('caf-loan', hearing.render([snapshot('2016-01-01', 10)]))

    def test_same_metric_has_distinct_dated_record_choices(self):
        item = snapshot('2016-01-02', 10)
        table = item['evidence']
        rows = table['records']
        rows.append(dict(rows[0], id='revision', available='2016-01-02', value=310))
        table['records_sha256'] = hashlib.sha256(json.dumps(rows, sort_keys=True).encode()).hexdigest()
        page = hearing.render([item])
        # Both rows have the same case and metric. The visible option text must
        # include the identity, not just use it as the hidden select value.
        option = next(line for line in page.splitlines() if "$('record').add(new Option(" in line)
        label, key = option.split('new Option(')[1].rsplit(',', 1)
        for field in ('r.id', 'r.available', 'r.value', 'r.unit'):
            self.assertIn(field, label)
        self.assertIn('r.id', key)
        self.assertIn('source_id:row().id', page)

    def test_balanced_rows_cannot_exceed_declared_storage_or_rewrite_the_tie(self):
        item = snapshot('2016-01-01', 75)
        trial = item['separate_exercise']
        repair = trial['options'][0]
        repair.update(capacity_m3=80, loss_limit_m3=5, spill_m3=15, loss_m3=5)
        expand = dict(repair, id='expand', corrective_alternative='repair',
                      capacity_m3=130, loss_limit_m3=20, spill_m3=0, loss_m3=20)
        trial.update(opening_m3=20, options=[repair, expand], least_unmet=['repair', 'expand'])
        hearing.render([item])
        for spill, loss, supplied, closing in [(0, 5, 90, 0), (16, 5, 74, 0),
                                               (15, 4, 76, 0), (15, 6, 74, 0),
                                               (15, 5, 74, 1)]:
            repair.update(spill_m3=spill, loss_m3=loss, supplied_m3=supplied,
                          closing_m3=closing, unmet_m3=100 - supplied)
            trial['least_unmet'] = ['repair'] if supplied > 75 else ['expand']
            with self.subTest(spill=spill, loss=loss, supplied=supplied), self.assertRaises(ValueError):
                hearing.render([item])

    def test_declared_limits_are_checked_even_when_only_one_is_present(self):
        for limits in (dict(capacity_m3=9), dict(loss_limit_m3=3)):
            item = snapshot('2016-01-01', 10)
            item['separate_exercise']['options'][0].update(limits)
            with self.subTest(limits=limits), self.assertRaises(ValueError):
                hearing.render([item])
