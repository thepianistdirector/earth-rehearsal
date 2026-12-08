"""Shape and length checks for tanduna/roadmap.json, the long-term roadmap Tanduna shows."""
from __future__ import annotations

import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
ROADMAP_JSON = ROOT / 'tanduna' / 'roadmap.json'


class RoadmapJsonTests(unittest.TestCase):
    def setUp(self) -> None:
        self.road = json.loads(ROADMAP_JSON.read_text(encoding='utf-8'))

    def assert_goals(self, goals: list[str]) -> None:
        self.assertIsInstance(goals, list)
        self.assertTrue(goals)
        for goal in goals:
            self.assertIsInstance(goal, str)
        self.assertLessEqual(len(goals), 8)
        for goal in goals:
            self.assertTrue(goal.strip())
            self.assertLessEqual(len(goal), 240, goal)

    def test_exact_top_level_shape(self) -> None:
        self.assertEqual(set(self.road), {'vision', 'horizons', 'quarters'})
        self.assertIsInstance(self.road['vision'], str)
        self.assertTrue(self.road['vision'].strip())
        self.assertLessEqual(len(self.road['vision']), 1200)

    def test_horizons_are_five_three_and_one_year(self) -> None:
        self.assertEqual([h['label'] for h in self.road['horizons']], ['5 years', '3 years', '12 months'])
        for horizon in self.road['horizons']:
            self.assertEqual(set(horizon), {'label', 'summary', 'goals'})
            self.assertIsInstance(horizon['summary'], str)
            self.assertTrue(horizon['summary'].strip())
            self.assertLessEqual(len(horizon['summary']), 800)
            self.assert_goals(horizon['goals'])

    def test_four_quarters_now_next_later(self) -> None:
        quarters = self.road['quarters']
        self.assertEqual([q['label'] for q in quarters],
                         ['Q1 · Dec 2026–Feb 2027', 'Q2 · Mar–May 2027', 'Q3 · Jun–Aug 2027', 'Q4 · Sep–Nov 2027'])
        self.assertEqual([q['status'] for q in quarters], ['now', 'next', 'later', 'later'])
        for quarter in quarters:
            self.assertEqual(set(quarter), {'label', 'status', 'theme', 'summary', 'goals'})
            for key in ('theme', 'summary'):
                self.assertIsInstance(quarter[key], str)
                self.assertTrue(quarter[key].strip())
            self.assertLessEqual(len(quarter['theme']), 120)
            self.assertLessEqual(len(quarter['summary']), 800)
            self.assert_goals(quarter['goals'])

    def test_roadmap_markdown_carries_the_same_text(self) -> None:
        roadmap = (ROOT / 'ROADMAP.md').read_text(encoding='utf-8')
        self.assertIn(self.road['vision'], roadmap)
        for item in self.road['horizons'] + self.road['quarters']:
            self.assertIn(item['summary'], roadmap)
            for goal in item['goals']:
                self.assertIn(goal, roadmap)

    def assert_check_fails_in_copy(self, relative: str, change) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            copy = Path(tmp) / 'repo'
            shutil.copytree(ROOT, copy, ignore=shutil.ignore_patterns('.git', '__pycache__', 'scenarios', 'src'))
            target = copy / 'tanduna' / relative
            data = json.loads(target.read_text(encoding='utf-8'))
            change(data)
            target.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
            result = subprocess.run([sys.executable, '-I', str(ROOT / 'tools' / 'render_plan.py'), '--check', '--root', str(copy)],
                                    capture_output=True, text=True)
            self.assertNotEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertIn('ROADMAP.md', result.stdout)

    def test_render_check_reads_roadmap_json_from_the_given_root(self) -> None:
        def change(road):
            road['vision'] = road['vision'] + ' Changed only in the copy.'
        self.assert_check_fails_in_copy('roadmap.json', change)

    def test_render_check_reads_quarter_json_from_the_given_root(self) -> None:
        def change(quarter):
            quarter['quests'][0]['title'] = quarter['quests'][0]['title'] + ' (changed only in the copy)'
        self.assert_check_fails_in_copy('quarter-2026-12.json', change)

if __name__ == '__main__':
    unittest.main()
