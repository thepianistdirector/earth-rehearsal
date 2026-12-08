"""Shape and length checks for tanduna/roadmap.json, the long-term roadmap Tanduna shows."""
from __future__ import annotations

import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
ROADMAP_JSON = ROOT / 'tanduna' / 'roadmap.json'


class RoadmapJsonTests(unittest.TestCase):
    def setUp(self) -> None:
        self.road = json.loads(ROADMAP_JSON.read_text(encoding='utf-8'))

    def assert_goals(self, goals: list[str]) -> None:
        self.assertTrue(goals)
        self.assertLessEqual(len(goals), 8)
        for goal in goals:
            self.assertTrue(goal.strip())
            self.assertLessEqual(len(goal), 240, goal)

    def test_exact_top_level_shape(self) -> None:
        self.assertEqual(set(self.road), {'vision', 'horizons', 'quarters'})
        self.assertTrue(self.road['vision'].strip())
        self.assertLessEqual(len(self.road['vision']), 1200)

    def test_horizons_are_five_three_and_one_year(self) -> None:
        self.assertEqual([h['label'] for h in self.road['horizons']], ['5 years', '3 years', '12 months'])
        for horizon in self.road['horizons']:
            self.assertEqual(set(horizon), {'label', 'summary', 'goals'})
            self.assertLessEqual(len(horizon['summary']), 800)
            self.assert_goals(horizon['goals'])

    def test_four_quarters_now_next_later(self) -> None:
        quarters = self.road['quarters']
        self.assertEqual([q['label'] for q in quarters],
                         ['Q1 · Dec 2026–Feb 2027', 'Q2 · Mar–May 2027', 'Q3 · Jun–Aug 2027', 'Q4 · Sep–Nov 2027'])
        self.assertEqual([q['status'] for q in quarters], ['now', 'next', 'later', 'later'])
        for quarter in quarters:
            self.assertEqual(set(quarter), {'label', 'status', 'theme', 'summary', 'goals'})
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


if __name__ == '__main__':
    unittest.main()
