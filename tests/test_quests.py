"""Validation tests for the canonical Tanduna quest catalog."""
from __future__ import annotations

import json
from pathlib import Path
import re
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


class QuestCatalogTests(unittest.TestCase):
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
                    target.exists(),
                    f'Quest {qid} references missing scope path: {rel}',
                )
            self.assertIn('quest', quest['labels'])
            self.assertTrue(str(quest['test_command']).strip())
            self.assertTrue(str(quest['expected_deliverable']).strip())
            self.assertIn(quest.get('status'), {'open', 'done'}, f'{qid} status must be open or done')

        self.assertTrue(
            any('good first issue' in q['labels'] for q in quests),
            'At least one quest should be labeled good first issue',
        )

    def test_every_quest_ladders_to_a_declared_vision_target(self) -> None:
        roadmap = (ROOT / 'ROADMAP.md').read_text(encoding='utf-8')
        # Target rows look like: | **G1** | <target> | <measured by> | <quarter> |
        rows = re.findall(r'^\| \*\*(G\d+)\*\* \|([^|]+)\|([^|]+)\|([^|]+)\|$', roadmap, re.MULTILINE)
        targets = [row[0] for row in rows]
        self.assertGreaterEqual(len(targets), 4, 'ROADMAP.md must declare measurable 12-month targets G1..Gn')
        self.assertEqual(len(targets), len(set(targets)), 'Duplicate vision target id in ROADMAP.md')
        for target_id, _target, measured_by, _quarter in rows:
            self.assertRegex(measured_by, r'\d', f'{target_id} needs a numeric measure')

        payload = json.loads((ROOT / 'tanduna' / 'quests.json').read_text(encoding='utf-8'))
        covered: set[str] = set()
        for quest in payload['quests']:
            ladders = quest.get('ladders_to')
            self.assertIsInstance(ladders, list, f'{quest["id"]} needs ladders_to')
            self.assertTrue(ladders, f'{quest["id"]} must ladder to at least one target')
            for target_id in ladders:
                self.assertIn(target_id, targets, f'{quest["id"]} ladders to undeclared target {target_id}')
            covered.update(ladders)
        self.assertEqual(set(targets) - covered, set(), 'Every vision target needs at least one quest')


if __name__ == '__main__':
    unittest.main()
