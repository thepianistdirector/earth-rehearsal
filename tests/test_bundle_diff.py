"""Exercise the read-only replay check through the real command line."""
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

CLI = Path(__file__).resolve().parents[1] / 'earth.py'


class ReplayTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.a, self.b = (Path(tmp.name) / name for name in ('first', 'second'))

    def cli(self, *args, code=0):
        run = subprocess.run([sys.executable, '-I', CLI, *args], capture_output=True,
                             text=True, timeout=60)
        self.assertEqual(run.returncode, code, run.stdout + run.stderr)
        return run.stdout + run.stderr

    def test_verified_network_replay_and_corrupt_artifacts(self):
        self.cli('catchment', 'run', '--out', self.a)
        self.cli('catchment', 'reproduce', self.a, '--out', self.b)
        result = self.cli('diff', self.a, self.b)
        self.assertIn('Science identical', result)
        self.assertIn('Provenance differs', result)
        csv = self.b / 'trajectories.csv'
        data = csv.read_bytes()
        csv.write_bytes(b'!' + data[1:])
        refusal = self.cli('diff', self.a, self.b, code=2)
        self.assertIn('trajectories.csv', refusal)
        self.assertNotIn('Science', refusal)
        self.assertEqual(csv.read_bytes(), b'!' + data[1:])
        (self.b / 'manifest.json').write_text('{}')
        refusal = self.cli('diff', self.a, self.b, code=2)
        self.assertIn('manifest', refusal)
        self.assertNotIn('Science', refusal)

    def test_valid_changed_assumption(self):
        self.cli('catchment', 'run', '--out', self.a)
        self.cli('catchment', 'run', '--source-factor', '0.9', '--out', self.b)
        result = self.cli('diff', self.a, self.b, code=1)
        self.assertIn('Science differs', result)
        self.assertIn('study.json', result)
        self.assertIn('trajectories.csv', result)

    def test_box_and_observation_replays(self):
        for kind in ([], ['observations']):
            a, b = self.a / str(len(kind)), self.b / str(len(kind))
            self.cli(*kind, 'run', '--out', a)
            self.cli(*kind, 'reproduce', a, '--out', b)
            self.assertIn('Science identical', self.cli('diff', a, b))

    def test_refuse_unsealed_folder(self):
        self.a.mkdir()
        self.assertIn('REFUSED', self.cli('diff', self.a, self.a, code=2))

    def test_campaign_replay_with_invalid_sample(self):
        import json
        path = CLI.parent / 'scenarios' / 'campaign-001.json'
        protocol = json.loads(path.read_text(encoding='utf-8'))
        protocol['cases'] = [protocol['cases'][0], protocol['cases'][-1]]
        copy = self.a.with_suffix('.json')
        copy.write_text(json.dumps(protocol), encoding='utf-8')
        self.cli('campaign', 'run', '--protocol', copy, '--out', self.a)
        self.cli('campaign', 'reproduce', self.a, '--out', self.b)
        self.assertIn('Science identical', self.cli('diff', self.a, self.b))
