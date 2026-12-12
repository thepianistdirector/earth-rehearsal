"""Exercise a bounded, offline comparison through the documented interface."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

TOOL = Path(__file__).resolve().parents[1] / 'tools' / 'block.py'


class BlockStudyTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name) / 'block'

    def cli(self, *args, code=0):
        run = subprocess.run([sys.executable, '-I', TOOL, *args], capture_output=True,
                             text=True, timeout=150)
        self.assertEqual(run.returncode, code, run.stdout + run.stderr)
        return run.stdout + run.stderr

    def test_reversal_with_uncertainty_and_invalid_attempt(self):
        self.cli('run', '--factors', '0.55,0.58,0.60,1.1', '--out', self.path)
        report = self.path / 'index.html'
        html = report.read_text(encoding='utf-8')
        for token in ('0.55 to 0.6', 'Unresolved', '3 of 4', 'INVALID', '0.251584',
                      'kg', 'm³/s', 'protocol.json', 'result.json', 'unknown', 'A0_KNOWN_ANSWER'):
            self.assertIn(token, html)
        self.assertNotIn('https:', html)
        self.assertIn('VERIFIED', self.cli('inspect', self.path))
        self.cli('run', '--out', self.path, code=2)
        self.assertEqual(report.read_text(encoding='utf-8'), html)
        report.write_text(html.replace('INVALID', 'SUCCESS'), encoding='utf-8')
        self.assertIn('index.html', self.cli('inspect', self.path, code=2))

        # Even a consistent set of replacement hashes cannot hide an omitted failure.
        digest = lambda file: hashlib.sha256(file.read_bytes()).hexdigest()
        archive = self.path / 'archive.json'
        manifest = json.loads(archive.read_bytes())
        manifest['files']['index.html'] = {'sha256': digest(report), 'bytes': report.stat().st_size}
        archive.write_text(json.dumps(manifest))
        marker = self.path / 'complete.json'
        complete = json.loads(marker.read_bytes())
        complete['archive_sha256'] = digest(archive)
        marker.write_text(json.dumps(complete))
        self.assertIn('reconstructed evidence', self.cli('inspect', self.path, code=2))

    def test_one_sided_and_replay(self):
        self.cli('run', '--factors', '0.25,0.5', '--capacity', '0.4', '--out', self.path)
        html = (self.path / 'index.html').read_bytes()
        self.assertIn(b'No reversal', html)
        self.assertIn(b'0.25 to 0.5', html)
        replay = self.path.with_name('again')
        before = set(self.path.rglob('*'))
        # Creating the unresolved parents would add an empty folder to the source.
        alias = self.path / 'transient' / '..' / '..' / replay.name
        self.cli('reproduce', self.path, '--out', alias)
        self.assertEqual(set(self.path.rglob('*')), before)
        self.assertEqual(html, (replay / 'index.html').read_bytes())
        self.cli('reproduce', self.path, '--out', self.path / 'nested', code=2)
        self.assertFalse((self.path / 'nested').exists())

    def test_input_refusals_leave_no_partial_directory(self):
        for grid in ('0.9,0.5', '0.2,0.2', '0.4,nan', '0.5', '0,1,2,3,4,5,6,7,8'):
            self.cli('run', '--factors', grid, '--out', self.path, code=2)
            self.assertFalse(self.path.exists())

    def test_resealed_invalid_reason_is_checked_independently(self):
        self.cli('run', '--factors', '0.5,1.1', '--out', self.path)
        evidence = self.path / 'evidence'
        attempts = json.loads((evidence / 'attempts.json').read_bytes())
        self.assertEqual(attempts[-1]['status'], 'INVALID')
        original = attempts[-1]['reason']
        from html import escape
        for path in (evidence / 'attempts.json', evidence / 'report.html', self.path / 'index.html'):
            old = json.dumps(original)[1:-1] if path.suffix == '.json' else escape(original)
            text = path.read_text(encoding='utf-8')
            self.assertIn(old, text)
            path.write_text(text.replace(old, 'Unrelated explanation'), encoding='utf-8')
        for folder in (evidence, self.path):
            manifest = folder / 'archive.json'
            header = json.loads(manifest.read_bytes())
            for name in header['files']:
                data = (folder / name).read_bytes()
                header['files'][name] = dict(bytes=len(data), sha256=hashlib.sha256(data).hexdigest())
            manifest.write_text(json.dumps(header))
            marker = folder / 'complete.json'
            stamp = json.loads(marker.read_bytes())
            stamp['archive_sha256'] = hashlib.sha256(manifest.read_bytes()).hexdigest()
            marker.write_text(json.dumps(stamp))
        self.assertIn('reason', self.cli('inspect', self.path, code=2))

    def test_replay_refuses_a_dangling_destination(self):
        self.cli('run', '--factors', '0.5,1.1', '--out', self.path)
        dangling = self.path.with_name('link')
        target = self.path.with_name('missing')
        dangling.symlink_to(target, target_is_directory=True)
        self.cli('reproduce', self.path, '--out', dangling, code=2)
        self.assertTrue(dangling.is_symlink())
        self.assertFalse(target.exists())
