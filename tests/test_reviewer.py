"""An offline assistant suggests a reading. The human decides what to propose."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))
from earth_rehearsal.reviewer import suggest, propose


def digest(data):
    return hashlib.sha256(json.dumps(data, sort_keys=True).encode()).hexdigest()


class ReviewerTests(unittest.TestCase):
    def setUp(self):
        self.path = ROOT / 'scenarios' / 'reviewer-example.json'
        self.case = json.loads(self.path.read_bytes())
        self.question = 'Was the loan paid?'

    def test_conflict_to_checked_human_note(self):
        suggestion = suggest(self.case, self.question)
        self.assertEqual(suggestion['status'], 'CONFLICT')
        self.assertEqual(suggestion['suggested'], 'paid')
        self.assertEqual(suggestion['recorded'], 'financing')
        self.assertIn('paid', suggestion['matched_terms'])
        change = propose(self.case, suggestion, 'Only the loan was approved.')
        self.assertEqual(change, dict(id='loan', base=self.case['revision'], before='',
                                      after='Only the loan was approved.'))
        self.assertEqual(self.case, json.loads(self.path.read_bytes()))
        run = subprocess.run([sys.executable, '-I', ROOT / 'tools/reviewer.py', self.path,
                              self.question], capture_output=True, check=True)
        self.assertEqual(json.loads(run.stdout), suggestion)

    def test_unknown_ambiguous_and_negated_questions(self):
        for question in ('Fish migration?', 'not paid', 'planned or paid', 'loan'):
            result = suggest(self.case, question)
            self.assertEqual(result['status'], 'ABSTAIN', question)
            with self.assertRaises(ValueError):
                propose(self.case, result, 'Do not decide.')
        self.assertEqual(suggest(self.case, 'Was financing approved?')['status'], 'MATCH')

    def test_stale_or_forged_suggestions_are_rejected(self):
        suggestion = suggest(self.case, self.question)
        for invalid in (dict(suggestion, recorded='paid'), dict(suggestion, base='old')):
            with self.assertRaises(ValueError):
                propose(self.case, invalid, 'A note')
        with self.assertRaises(ValueError):
            propose(self.case, suggestion, '  ')
        self.case['notes']['loan'] = 'Manual edit.'
        with self.assertRaises(ValueError):
            suggest(self.case, self.question)
        self.case['revision'] = digest({k: v for k, v in self.case.items() if k != 'revision'})
        with self.assertRaises(ValueError):
            propose(self.case, suggestion, 'Would erase the manual change.')

    def test_only_a_matching_hearing_note_can_enter_a_preview(self):
        suggestion = suggest(self.case, self.question)
        records = self.case['records']
        source = dict(schema='decision-sources/1', records=records, as_of=self.case['as_of'],
                      records_sha256=digest(records))
        receipt = dict(schema='hearing-note/1', as_of=self.case['as_of'], source_id='loan',
                       kind='financing', snapshot_sha256=records[0]['snapshot_sha256'],
                       records_sha256=digest(records), review_note='Payment unknown.')
        proposal = propose(self.case, suggestion, receipt=receipt, source=source)
        self.assertEqual(proposal['after'], 'Payment unknown.')
        for field in ('snapshot_sha256', 'records_sha256', 'source_id', 'kind', 'as_of'):
            with self.assertRaises(ValueError):
                propose(self.case, suggestion, receipt=dict(receipt, **{field: 'different'}), source=source)

    def test_unversioned_hearing_note_cannot_replace_a_manual_edit(self):
        records = self.case['records']
        source = dict(schema='decision-sources/1', records=records, as_of=self.case['as_of'],
                      records_sha256=digest(records))
        receipt = dict(schema='hearing-note/1', as_of=self.case['as_of'], source_id='loan',
                       kind='financing', snapshot_sha256=records[0]['snapshot_sha256'],
                       records_sha256=digest(records), review_note='An older interpretation.')
        manual = dict(id='loan', before='', after='New evidence.', base=self.case['revision'])
        self.case.update(notes={'loan': manual['after']}, history=[manual])
        self.case['revision'] = digest({k: v for k, v in self.case.items() if k != 'revision'})
        fresh = suggest(self.case, self.question)
        with self.assertRaisesRegex(ValueError, 'manual'):
            propose(self.case, fresh, receipt=receipt, source=source)
        merged = propose(self.case, fresh, 'Reviewed both notes. Payment remains unknown.')
        self.assertEqual(merged['before'], manual['after'])
