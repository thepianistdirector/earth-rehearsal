"""Project images for Tanduna: listed in docs/assets/tanduna/images.json and within Tanduna's upload limits."""
from __future__ import annotations

import importlib.util
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
FOLDER = ROOT / 'docs' / 'assets' / 'tanduna'
MANIFEST = FOLDER / 'images.json'
MAX_IMAGE_BYTES = 3 * 1024 * 1024
MAX_TOTAL_BYTES = 8 * 1024 * 1024
MAX_IMAGES = 6
SIGNATURES = {
    '.png': (b'\x89PNG\r\n\x1a\n',),
    '.jpg': (b'\xff\xd8\xff',),
    '.jpeg': (b'\xff\xd8\xff',),
    '.webp': (b'RIFF',),
}
WEBP_TAG = b'WEBP'


class TandunaImagesTests(unittest.TestCase):
    def setUp(self) -> None:
        self.entries = json.loads(MANIFEST.read_text(encoding='utf-8'))

    def test_manifest_shape_and_single_cover_first(self) -> None:
        self.assertIsInstance(self.entries, list)
        self.assertGreaterEqual(len(self.entries), 1)
        self.assertLessEqual(len(self.entries), MAX_IMAGES)
        covers = [e for e in self.entries if e.get('cover') is True]
        self.assertEqual(len(covers), 1, 'exactly one image must be the cover')
        self.assertIs(self.entries[0].get('cover'), True, 'the cover must be listed first')
        for entry in self.entries:
            self.assertLessEqual(set(entry), {'file', 'altText', 'cover', 'caption'})
            if 'cover' in entry:
                self.assertIsInstance(entry['cover'], bool, f"{entry['file']}: cover must be true or false")
            self.assertTrue(entry['altText'].strip())
            self.assertLessEqual(len(entry['altText']), 300)

    def test_files_exist_with_allowed_type_and_size(self) -> None:
        total = 0
        names = [e['file'] for e in self.entries]
        self.assertEqual(len(names), len(set(names)))
        for name in names:
            self.assertEqual(Path(name).name, name, f'{name} must be a bare file name in docs/assets/tanduna/')
            path = FOLDER / name
            self.assertTrue(path.is_file(), f'{name} is listed but missing')
            suffix = path.suffix.lower()
            self.assertIn(suffix, SIGNATURES, f'{name} must be PNG, JPEG or WebP')
            head = path.read_bytes()[:12]
            self.assertTrue(any(head.startswith(sig) for sig in SIGNATURES[suffix]), f'{name} content does not match its extension')
            if suffix == '.webp':
                self.assertEqual(head[8:12], WEBP_TAG, f'{name} is a RIFF file but not WebP')
            size = path.stat().st_size
            self.assertLessEqual(size, MAX_IMAGE_BYTES, f'{name} is larger than 3 MiB')
            total += size
        self.assertLessEqual(total, MAX_TOTAL_BYTES)

    def test_every_image_in_the_folder_is_listed(self) -> None:
        on_disk = {p.name for p in FOLDER.iterdir() if p.suffix.lower() in SIGNATURES}
        self.assertEqual(on_disk, {e['file'] for e in self.entries})

    def test_release_package_includes_every_listed_image(self) -> None:
        spec = importlib.util.spec_from_file_location('package_release', ROOT / 'tools' / 'package_release.py')
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        packaged = {name for name, _ in module.inputs()}
        for entry in self.entries:
            self.assertIn(f"docs/assets/tanduna/{entry['file']}", packaged)
        self.assertIn('docs/assets/tanduna/images.json', packaged)


if __name__ == '__main__':
    unittest.main()
