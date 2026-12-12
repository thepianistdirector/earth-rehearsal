"""An exported review cannot silently edit the source or overwrite human work."""
from pathlib import Path
import json
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))
from earth_rehearsal import packet


class PacketTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.base = Path(self.tmp.name)
        self.folder = self.base / 'original'
        row = dict(id='loan', case='example', available='2025-10-11', kind='financing',
                   metric='loan', value=130, unit='USD', note='Reported loan',
                   url='https://example.org/loan', snapshot_sha256='b' * 64)
        rows = [row, dict(row, id='other', note='private data')]
        self.source = dict(schema='decision-sources/1', as_of='2025-10-12', records=rows,
                           records_sha256=packet.digest(rows))
        self.case = packet.select(self.source, ['loan'])
        self.proposal = dict(base=self.case['revision'], id='loan', before='', after='Confirm financing.')

    def test_selective_and_untrusted(self):
        packet.write(self.folder, self.case)
        for path in self.folder.iterdir():
            self.assertNotIn('private data', path.read_text(encoding='utf-8'))
        self.assertEqual(packet.read(self.folder), self.case)
        with self.assertRaises(FileExistsError):
            packet.write(self.folder, self.case)
        with self.assertRaises(ValueError):
            packet.preview(self.case, dict(self.proposal, kind='paid'))
        for ids in [[], ['absent'], ['loan', 'loan']]:
            with self.assertRaises(ValueError):
                packet.select(self.source, ids)
        self.source['records'][0]['kind'] = 'paid'
        with self.assertRaises(ValueError):
            packet.select(self.source, ['loan'])
        (self.folder / 'case.json').write_text('{}')
        with self.assertRaises(ValueError):
            packet.read(self.folder)

    def test_human_approval_staleness_and_recovery(self):
        preview = packet.preview(self.case, self.proposal)
        self.assertEqual(preview['after'], 'Confirm financing.')
        with self.assertRaises(ValueError):
            packet.accept(self.case, dict(self.proposal, after='Different'), preview['digest'])
        current = packet.accept(self.case, self.proposal, preview['digest'])
        with self.assertRaisesRegex(ValueError, 'stale'):
            packet.preview(current, self.proposal)
        recovered = packet.undo(current, current['revision'])
        self.assertEqual(recovered['notes'], self.case['notes'])
        self.assertNotEqual(recovered['revision'], self.case['revision'])
        self.assertEqual(len(recovered['history']), 2)
        self.assertEqual(current['notes']['loan'], 'Confirm financing.')

    def test_cli_round_trip(self):
        source = self.base / 'source.json'
        source.write_text(json.dumps({'evidence': self.source}))
        def run(*args):
            return subprocess.run([sys.executable, '-I', ROOT / 'tools/packet.py', *args],
                                  capture_output=True, text=True, check=True).stdout
        run('export', source, '--ids', 'loan', '--out', self.folder)
        proposal = self.base / 'edit.json'
        proposal.write_text(json.dumps(self.proposal))
        token = json.loads(run('preview', self.folder, proposal))['digest']
        changed = self.base / 'updated'
        run('apply', self.folder, proposal, '--accept', token, '--out', changed)
        self.assertIn('Confirm financing.', (changed / 'brief.md').read_text())
        self.assertEqual(packet.read(self.folder)['history'], [])
        restored = self.base / 'restored'
        run('undo', changed, '--revision', packet.read(changed)['revision'], '--out', restored)
        self.assertEqual(packet.read(restored)['notes'], self.case['notes'])

    def test_template_after_manual_edit_is_inert(self):
        current = packet.accept(self.case, self.proposal, packet.digest(self.proposal))
        packet.write(self.folder, current)
        template = packet.load(self.folder / 'proposal.json')
        with self.assertRaises(ValueError):
            packet.preview(current, template)
        explicit = packet.preview(current, dict(template, after=''))
        self.assertEqual(explicit['before'], current['notes']['loan'])

    def test_output_creation_leaves_original_directory_unchanged(self):
        packet.write(self.folder, self.case)
        change = self.base / 'edit.json'
        change.write_text(json.dumps(self.proposal))
        before = sorted(self.folder.iterdir())
        alias = self.base / 'alias'
        alias.symlink_to(self.folder, target_is_directory=True)
        for target in (self.folder / 'nested', alias / 'nested',
                       self.folder / 'unused/../../fresh'):
            run = subprocess.run([sys.executable, '-I', ROOT / 'tools/packet.py', 'apply',
                                  self.folder, change, '--accept', packet.digest(self.proposal),
                                  '--out', target], capture_output=True)
            self.assertEqual(sorted(self.folder.iterdir()), before)
            self.assertEqual(run.returncode, 0 if target.name == 'fresh' else 2)
        self.assertEqual(packet.read(self.base / 'fresh')['notes']['loan'], self.proposal['after'])

    def test_incomplete_output_cannot_be_read(self):
        from unittest.mock import patch
        from earth_rehearsal import bundle
        original = bundle.atomic_write

        def interrupt(path, data):
            if path.name == 'case.json':
                raise OSError('interrupted')
            original(path, data)

        with patch.object(bundle, 'atomic_write', interrupt), self.assertRaises(OSError):
            packet.write(self.folder, self.case)
        with self.assertRaises(FileNotFoundError):
            packet.read(self.folder)
