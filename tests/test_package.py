"""Release packaging must not depend on host metadata left in the source tree."""
import hashlib
import pathlib
import shutil
import subprocess
import sys
import tarfile
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]


class PackageTests(unittest.TestCase):
    def test_finder_metadata_does_not_enter_or_change_the_archive(self):
        with tempfile.TemporaryDirectory() as folder:
            folder = pathlib.Path(folder)
            source = folder / 'source'
            shutil.copytree(ROOT, source, ignore=shutil.ignore_patterns('.git', 'runs', '__pycache__', '.venv', 'dist', '.cache', '.t', '.DS_Store'))
            def package(name):
                child = subprocess.run([sys.executable, 'tools/package_release.py', '--out', str(folder / name)], cwd=source, capture_output=True, text=True, timeout=120)
                self.assertEqual(child.returncode, 0, child.stderr)
                return hashlib.sha256((folder / name).read_bytes()).hexdigest()
            clean = package('clean.tar.gz')
            for place in ('scenarios', 'docs/benchmarks', 'docs/evidence/macos-v01-logs', 'tests/fixtures'):
                (source / place / '.DS_Store').write_bytes(b'host metadata')
            again = package('again.tar.gz')
            with tarfile.open(folder / 'again.tar.gz') as archive:
                self.assertEqual([name for name in archive.getnames() if name.endswith('.DS_Store')], [])
            self.assertEqual(again, clean)


if __name__ == '__main__':
    unittest.main()
