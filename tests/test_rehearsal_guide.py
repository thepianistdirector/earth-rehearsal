"""Keep the public rehearsal and the active quest index reproducible offline."""
import csv
import json
from pathlib import Path
import re
import shlex
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


class GuideTests(unittest.TestCase):
    def test_published_constraints_and_execution_order(self):
        plan = json.loads((ROOT / 'tanduna/active.json').read_text())
        roadmap = (ROOT / 'ROADMAP.md').read_text()
        seen = set()
        tasks = set()
        for demo in plan['demos']:
            self.assertIn(demo['outcome'], roadmap)
            for q in demo['quests']:
                self.assertNotIn(q['id'], seen)
                self.assertNotIn(q['taskId'], tasks)
                self.assertIn(q['taskId'], roadmap)
                self.assertTrue(set(q['after']) <= seen, q['id'])
                self.assertTrue(q['first'] and q['exclude'] and q['allowedPaths'])
                self.assertGreaterEqual(len(q['acceptanceCriteria']), 2)
                self.assertIn('python3 tools/render_plan.py --check', q['requiredCommands'])
                seen.add(q['id'])
                tasks.add(q['taskId'])
        self.assertEqual(len(seen), 40)
        self.assertEqual(len(plan['replacements']), 51)
        self.assertFalse(seen.intersection(plan['replacements']))
        self.assertTrue(set(plan['replacements'].values()) <= seen)

    def test_readme_walkthrough(self):
        guide = (ROOT / 'README.md').read_text(encoding='utf-8')
        commands = re.findall(r'^python3 earth.py (.+)$', guide, re.M)
        self.assertGreaterEqual(len(commands), 4)
        with tempfile.TemporaryDirectory() as tmp:
            for command in commands:
                run = subprocess.run([sys.executable, '-I', str(ROOT / 'earth.py'), *shlex.split(command)],
                                     cwd=tmp, capture_output=True, text=True, timeout=90)
                self.assertEqual(run.returncode, 0, command + run.stderr)
            output = Path(tmp) / 'runs/block'
            self.assertEqual((output / 'summary.csv').read_bytes(),
                             (Path(tmp) / 'runs/replay/summary.csv').read_bytes())
            summary = json.loads((output / 'summary.json').read_text())
            self.assertEqual(summary['counts'], dict(SUCCEEDED=5, INVALID=1, FAILED=0, NOT_RUN_BUDGET=0))
            with (output / 'summary.csv').open(newline='') as f:
                table = {(r['case'], r['arm']): r for r in csv.DictReader(f)}
            rows = {k: float(r['escaped_kg']) for k, r in table.items()}
            explanation = (ROOT / 'docs/BLOCK.md').read_text(encoding='utf-8')
            capture = table['default', 'OUTLET_CAPTURE']
            parts = [float(capture[k]) for k in ('mass_kg', 'stored_kg', 'unknown_kg', 'escaped_kg')]
            self.assertAlmostEqual(sum(parts), 9.0, places=10)
            for part in parts:
                self.assertIn(f'{part:.6f} kg', explanation)
            near = json.loads((Path(tmp) / 'runs/near/result.json').read_bytes())
            pair, = [r for r in near['evaluation']['comparisons']
                     if r['arms'] == ['SOURCE_REDUCTION', 'OUTLET_CAPTURE']]
            self.assertEqual(pair['status'], 'UNRESOLVED_NUMERICAL_ORDER')
            coarse, _, fine, _ = pair['differences']
            self.assertGreater(coarse, 0)
            self.assertLess(fine, 0)
            for value in (coarse, fine):
                self.assertIn(f'{value:+.6f} kg'.replace('-', '−'), explanation)
            for case in ('default', 'prevention_weak'):
                for arm in ('BASELINE', 'SOURCE_REDUCTION', 'OUTLET_CAPTURE'):
                    self.assertIn(f'{rows[case, arm]:.6f}', guide)
            self.assertLess(rows['default', 'SOURCE_REDUCTION'], rows['default', 'OUTLET_CAPTURE'])
            self.assertGreater(rows['prevention_weak', 'SOURCE_REDUCTION'], rows['prevention_weak', 'OUTLET_CAPTURE'])

    def test_cross_publication_prerequisites_in_public_briefs(self):
        plan = json.loads((ROOT / 'tanduna/active.json').read_text(encoding='utf-8'))
        by_id = {q['id']: q['after'] for d in plan['demos'] for q in d['quests']}
        for quest, earlier in [('ER-613', 'ER-303'), ('ER-615', 'ER-Q08'), ('ER-616', 'ER-Q10')]:
            self.assertIn(earlier, by_id[quest])

    def test_decision_waves_preserve_science_and_count_cases_separately(self):
        plan = json.loads((ROOT / 'tanduna/active.json').read_text(encoding='utf-8'))
        road = (ROOT / 'ROADMAP.md').read_text(encoding='utf-8')
        self.assertIn('50 versioned investment cases', road)
        self.assertIn('50 pinned public records', road)
        self.assertIn('2036', road)
        ids = {q['id'] for demo in plan['demos'] for q in demo['quests']}
        for demo in plan['demos'][:6]:
            trial = demo['investment']
            self.assertIn(trial['test'], road)
            self.assertTrue(set(trial['related']) <= ids)
            for field in ('first', 'deliverable', 'exclude', 'agent'):
                self.assertIn(trial[field], road)
        self.assertIn('ER-211', road)
        self.assertIn('second operator', road.lower())

    def test_trials_have_dated_predictions_and_recovery(self):
        from datetime import date, timedelta
        plan = json.loads((ROOT / 'tanduna/active.json').read_text(encoding='utf-8'))
        road = (ROOT / 'ROADMAP.md').read_text(encoding='utf-8')
        for demo in plan['demos'][:6]:
            trial = demo['investment']
            start = date.fromisoformat(trial['proposedOn'])
            self.assertEqual(start + timedelta(days=14), date.fromisoformat(trial['reviewOn']))
            for field in ('proposedOn', 'reviewOn', 'prediction', 'alternative'):
                self.assertTrue(trial[field])
                self.assertIn(trial[field], road)

    def test_walkthrough_platform_and_source_inventory(self):
        from unittest.mock import patch
        sys.path.insert(0, str(ROOT / 'tools'))
        import package_release
        # Inventory only. The walkthrough needs no calibration content.
        with patch.object(Path, 'read_bytes', return_value=b''):
            names = {name for name, _ in package_release.inputs()}
        for filename in ('docs/BLOCK.md', 'docs/INVESTMENTS.md'):
            with self.subTest(filename=filename):
                self.assertIn(filename, names)
        self.assertIn('requires POSIX', (ROOT / 'README.md').read_text(encoding='utf-8'))

    def test_review_guidance_distinguishes_author_and_reviewer_families(self):
        guidance = (ROOT / 'CONTRIBUTING.md').read_text(encoding='utf-8')
        self.assertIn('gpt-6.3-astra', guidance)
        self.assertIn('high effort or higher', guidance)
        self.assertIn('For OpenAI-authored work', guidance)
        self.assertIn('two other families', guidance)
        self.assertIn('#45', (ROOT / 'PROGRESS.md').read_text(encoding='utf-8'))
