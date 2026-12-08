"""Repository hygiene regression guard for LICENSE detection inside source packages."""
from __future__ import annotations

from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]


class RepoHygieneTests(unittest.TestCase):
    def test_license_has_no_leading_whitespace_and_preserves_agpl3(self) -> None:
        raw = (ROOT / 'LICENSE').read_text(encoding='utf-8')
        self.assertFalse(
            raw[:1].isspace(),
            'LICENSE must not start with leading whitespace so license detectors identify AGPL-3.0 reliably',
        )
        self.assertTrue(
            raw.startswith('GNU AFFERO GENERAL PUBLIC LICENSE\n'),
            'LICENSE must begin with the GNU AFFERO GENERAL PUBLIC LICENSE header',
        )
        self.assertIn('Version 3, 19 November 2007', raw)
        self.assertIn('END OF TERMS AND CONDITIONS', raw)


if __name__ == '__main__':
    unittest.main()
