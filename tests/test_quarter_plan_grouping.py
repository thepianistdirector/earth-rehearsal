"""The 6-wave grouping in tanduna/quarter-plan.json must match the canonical quarter definition."""
from __future__ import annotations

import json
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]
QUARTER = ROOT / 'tanduna' / 'quarter-2026-12.json'
GROUPING = ROOT / 'tanduna' / 'quarter-plan.json'
TASK_ID = re.compile(r'tsk_[0-9a-f]{32}')


class QuarterGroupingTests(unittest.TestCase):
    def setUp(self) -> None:
        self.quarter = json.loads(QUARTER.read_text(encoding='utf-8'))
        self.grouping = json.loads(GROUPING.read_text(encoding='utf-8'))

    def test_waves_match_names_dates_and_order(self) -> None:
        expected = [(w['tanduna_name'], w['dates']) for w in self.quarter['waves']]
        actual = [(w['name'], w['dates']) for w in self.grouping['waves']]
        self.assertEqual(actual, expected)

    def test_every_quest_appears_once_in_its_canonical_wave_and_order(self) -> None:
        for wave, planned in zip(self.quarter['waves'], self.grouping['waves']):
            expected = [q['id'] for q in self.quarter['quests'] if q['wave'] == wave['id']]
            self.assertEqual([q['quest'] for q in planned['quests']], expected, wave['id'])
        all_ids = [q['quest'] for w in self.grouping['waves'] for q in w['quests']]
        self.assertEqual(len(all_ids), len(set(all_ids)))

    def test_every_quest_names_one_distinct_tanduna_task(self) -> None:
        task_ids = [q['taskId'] for w in self.grouping['waves'] for q in w['quests']]
        for task_id in task_ids:
            self.assertIsNotNone(TASK_ID.fullmatch(task_id), task_id)
        self.assertEqual(len(task_ids), len(set(task_ids)))

    def test_dependencies_match_the_canonical_quests(self) -> None:
        listed = [d['quest'] for d in self.grouping['dependencies']]
        self.assertEqual(len(listed), len(set(listed)), 'one dependency entry per quest')
        expected = {q['id']: sorted(q['depends_on']) for q in self.quarter['quests'] if q['depends_on']}
        actual = {d['quest']: sorted(d['dependsOn']) for d in self.grouping['dependencies']}
        self.assertEqual(actual, expected)


if __name__ == '__main__':
    unittest.main()
