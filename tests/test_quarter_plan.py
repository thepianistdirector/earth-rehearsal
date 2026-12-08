"""Validation tests for the canonical next-quarter quest plan (tanduna/quarter-2026-12.json)."""
from __future__ import annotations

from datetime import date
import json
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]
QUARTER = ROOT / 'tanduna' / 'quarter-2026-12.json'
FIELDS = ('id', 'wave', 'title', 'size', 'difficulty', 'goal', 'instructions', 'acceptance_criteria',
          'allowed_paths', 'required_commands', 'depends_on', 'ladders_to', 'expected_deliverable', 'status')
BASE_COMMANDS = ('python3 -I -m unittest discover -s tests -v',
                 'python3 tools/validate_plan.py --self-test',
                 'python3 tools/render_plan.py --check')


class QuarterPlanTests(unittest.TestCase):
    def setUp(self) -> None:
        self.plan = json.loads(QUARTER.read_text(encoding='utf-8'))
        self.quests = self.plan['quests']
        self.waves = self.plan['waves']

    def test_waves_are_named_short_and_ordered(self) -> None:
        self.assertGreaterEqual(len(self.waves), 6)
        ids = [w['id'] for w in self.waves]
        self.assertEqual(len(ids), len(set(ids)))
        for wave in self.waves:
            self.assertTrue(wave['name'].strip())
            self.assertTrue(wave['outcome'].strip().endswith('.'), f"{wave['id']} outcome must be one sentence")
            self.assertIn(wave['month'], (1, 2, 3))
            count = sum(q['wave'] == wave['id'] for q in self.quests)
            self.assertGreaterEqual(count, 8, f"{wave['id']} holds fewer than 8 quests")
            self.assertLessEqual(count, 12, f"{wave['id']} holds more than 12 quests")
            self.assertLessEqual(len(wave['tanduna_name']), 80)
            self.assertTrue(wave['tanduna_name'].startswith(f"Wave {self.waves.index(wave) + 1} · "))
        months = [w['month'] for w in self.waves]
        self.assertEqual(months, sorted(months), 'waves must be listed in month order')

    def test_waves_last_one_to_two_weeks_and_do_not_overlap(self) -> None:
        previous_end = None
        for wave in self.waves:
            match = re.fullmatch(r'(\d{4}-\d{2}-\d{2}) to (\d{4}-\d{2}-\d{2})', wave['dates'])
            self.assertIsNotNone(match, f"{wave['id']} dates must read 'YYYY-MM-DD to YYYY-MM-DD'")
            start, end = (date.fromisoformat(part) for part in match.groups())
            days = (end - start).days + 1
            self.assertGreaterEqual(days, 7, f"{wave['id']} is shorter than one week")
            self.assertLessEqual(days, 14, f"{wave['id']} is longer than two weeks")
            if previous_end is not None:
                self.assertGreater(start, previous_end, f"{wave['id']} overlaps or precedes the previous wave")
            previous_end = end

    def test_quest_fields_sizes_and_unique_identity(self) -> None:
        self.assertGreaterEqual(len(self.quests), 50)
        self.assertLessEqual(len(self.quests), 70)
        seen_ids, seen_titles = set(), set()
        wave_ids = {w['id'] for w in self.waves}
        for quest in self.quests:
            for field in FIELDS:
                self.assertIn(field, quest, f"{quest.get('id')} missing {field}")
            self.assertNotIn(quest['id'], seen_ids)
            seen_ids.add(quest['id'])
            title = quest['title'].strip().casefold()
            self.assertNotIn(title, seen_titles)
            seen_titles.add(title)
            self.assertIn(quest['wave'], wave_ids)
            self.assertIn(quest['size'], ('S', 'M'), f"{quest['id']} must fit one agent run")
            self.assertIn(quest['difficulty'], ('easy', 'medium', 'hard'))
            sentences = [s for s in re.split(r'(?<=[.!?])\s+', quest['goal'].strip()) if s]
            self.assertGreaterEqual(len(sentences), 2, f"{quest['id']} goal needs 2-3 sentences")
            self.assertLessEqual(len(sentences), 3, f"{quest['id']} goal needs 2-3 sentences")
            self.assertGreaterEqual(len(quest['instructions']), 2)
            self.assertGreaterEqual(len(quest['acceptance_criteria']), 2)
            self.assertEqual(quest['status'], 'open')
            for command in BASE_COMMANDS:
                self.assertIn(command, quest['required_commands'])

    def test_dependencies_point_backwards_inside_the_plan(self) -> None:
        order = [q['id'] for q in self.quests]
        wave_order = [w['id'] for w in self.waves]
        by_id = {q['id']: q for q in self.quests}
        for quest in self.quests:
            for dep in quest['depends_on']:
                self.assertIn(dep, by_id, f"{quest['id']} depends on unknown {dep}")
                self.assertLess(order.index(dep), order.index(quest['id']))
                self.assertLessEqual(wave_order.index(by_id[dep]['wave']), wave_order.index(quest['wave']))

    def test_allowed_paths_stay_inside_existing_folders(self) -> None:
        for quest in self.quests:
            self.assertTrue(quest['allowed_paths'])
            for rel in quest['allowed_paths']:
                self.assertFalse(rel.startswith('/') or '..' in rel.split('/'), rel)
                self.assertFalse(rel.startswith('plan/lineage'), rel)
                target = ROOT / rel.rstrip('/')
                parent = target if rel.endswith('/') else target.parent
                # New files may be created, but only inside folders that already exist (or one new folder level).
                self.assertTrue(parent.exists() or parent.parent.exists(), f"{quest['id']}: {rel}")

    def test_every_quest_ladders_to_a_declared_target(self) -> None:
        roadmap = (ROOT / 'ROADMAP.md').read_text(encoding='utf-8')
        targets = set(re.findall(r'^\| \*\*(G\d+)\*\* \|', roadmap, re.MULTILINE))
        self.assertTrue(targets)
        for quest in self.quests:
            self.assertTrue(quest['ladders_to'])
            self.assertTrue(set(quest['ladders_to']) <= targets, quest['id'])

    def test_already_published_quests_exist_in_the_catalog(self) -> None:
        catalog = json.loads((ROOT / 'tanduna' / 'quests.json').read_text(encoding='utf-8'))
        open_ids = {q['id'] for q in catalog['quests'] if q['status'] == 'open'}
        wave_ids = {w['id'] for w in self.waves}
        listed = []
        for key, ids in self.plan['already_published'].items():
            if key == 'note':
                continue
            self.assertIn(key, wave_ids)
            listed.extend(ids)
        self.assertEqual(len(listed), len(set(listed)))
        self.assertTrue(set(listed) <= open_ids)

    def test_roadmap_lists_every_wave_and_quest(self) -> None:
        roadmap = (ROOT / 'ROADMAP.md').read_text(encoding='utf-8')
        for wave in self.waves:
            self.assertIn(wave['name'], roadmap)
        for quest in self.quests:
            self.assertIn(f"`{quest['id']}` {quest['title']}", roadmap)


if __name__ == '__main__':
    unittest.main()
