"""Validation tests for Tanduna quests, launch roadmap, README, and status docs."""
from __future__ import annotations

import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
REQUIRED_QUEST_FIELDS = (
    'id',
    'title',
    'objective',
    'acceptance_criteria',
    'scope_paths',
    'test_command',
    'expected_deliverable',
    'difficulty',
    'milestone',
    'labels',
)
VALID_DIFFICULTIES = {'easy', 'medium', 'hard'}


class LaunchReadinessTests(unittest.TestCase):
    def test_tanduna_quests_schema_and_scope(self) -> None:
        quests_path = ROOT / 'tanduna' / 'quests.json'
        self.assertTrue(quests_path.is_file(), 'tanduna/quests.json must exist')
        payload = json.loads(quests_path.read_text(encoding='utf-8'))
        self.assertEqual(payload.get('project'), 'earth-rehearsal')
        quests = payload.get('quests')
        self.assertIsInstance(quests, list)
        self.assertGreaterEqual(len(quests), 6)
        self.assertLessEqual(len(quests), 12)

        seen_ids: set[str] = set()
        seen_titles: set[str] = set()
        for quest in quests:
            for field in REQUIRED_QUEST_FIELDS:
                self.assertIn(field, quest, f'Quest missing required field {field}: {quest}')
            qid = quest['id']
            self.assertNotIn(qid, seen_ids, f'Duplicate quest id: {qid}')
            seen_ids.add(qid)
            title_key = quest['title'].strip().casefold()
            self.assertNotIn(title_key, seen_titles, f'Duplicate quest title: {quest["title"]}')
            seen_titles.add(title_key)
            self.assertIn(quest['difficulty'], VALID_DIFFICULTIES)
            self.assertIsInstance(quest['acceptance_criteria'], list)
            self.assertGreaterEqual(len(quest['acceptance_criteria']), 2)
            self.assertIsInstance(quest['scope_paths'], list)
            self.assertGreaterEqual(len(quest['scope_paths']), 1)
            for rel in quest['scope_paths']:
                target = ROOT / rel.rstrip('/')
                self.assertTrue(
                    target.exists() or target.parent.exists(),
                    f'Quest {qid} references unknown scope path: {rel}',
                )
            self.assertIn('quest', quest['labels'])
            self.assertTrue(str(quest['test_command']).strip())
            self.assertTrue(str(quest['expected_deliverable']).strip())

        self.assertTrue(
            any('good first issue' in q['labels'] for q in quests),
            'At least one quest should be labeled good first issue',
        )

    def test_roadmap_has_ambitious_12_month_vision_and_four_quarters(self) -> None:
        roadmap = (ROOT / 'ROADMAP.md').read_text(encoding='utf-8')
        for marker in (
            '12-Month Vision',
            'Quarter 1',
            'Quarter 2',
            'Quarter 3',
            'Quarter 4',
            'SWMM',
            'EPANET',
            'W27',
        ):
            self.assertIn(marker, roadmap, f'ROADMAP.md missing expected section/marker: {marker}')

    def test_readme_progress_blockers_and_contributing_are_current(self) -> None:
        readme = (ROOT / 'README.md').read_text(encoding='utf-8')
        for marker in ('tanduna.com', 'tanduna/quests.json', 'AGPL-3.0', 'SWMM', 'EPANET'):
            self.assertIn(marker, readme, f'README.md missing expected launch marker: {marker}')
        for filename in ('PROGRESS.md', 'BLOCKERS.md', 'CONTRIBUTING.md'):
            path = ROOT / filename
            self.assertTrue(path.is_file(), f'{filename} must exist')
            text = path.read_text(encoding='utf-8')
            self.assertTrue(text.strip(), f'{filename} must not be empty')
            self.assertNotIn('/' + 'Users/', text, f'{filename} must not contain local user home paths')


if __name__ == '__main__':
    unittest.main()
