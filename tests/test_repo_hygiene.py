"""Repository hygiene checks for license detection, agent governance, and CI gates."""
from __future__ import annotations

import json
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

    def test_agents_md_documents_direction_and_verification(self) -> None:
        agents_path = ROOT / 'AGENTS.md'
        self.assertTrue(agents_path.is_file(), 'AGENTS.md must exist at repository root')
        text = agents_path.read_text(encoding='utf-8')
        for marker in (
            'multi-domain scientific platform',
            'SWMM',
            'EPANET',
            'validate_plan.py',
            'render_plan.py',
            'AGPL-3.0',
        ):
            self.assertIn(marker, text, f'AGENTS.md missing expected guidance: {marker}')

    def test_review_models_and_ci_workflows_exist(self) -> None:
        models_path = ROOT / '.github' / 'review-models.json'
        self.assertTrue(models_path.is_file(), '.github/review-models.json must exist')
        data = json.loads(models_path.read_text(encoding='utf-8'))
        models = data.get('models')
        self.assertIsInstance(models, dict)
        self.assertEqual(models.get('claude-opus-5-5'), 'anthropic')
        self.assertEqual(models.get('gpt-6.2-astra'), 'openai')
        self.assertEqual(models.get('gemini-4-neon'), 'google')
        self.assertTrue((ROOT / '.github' / 'workflows' / 'ci.yml').is_file())
        self.assertTrue((ROOT / '.github' / 'workflows' / 'review-bound.yml').is_file())


if __name__ == '__main__':
    unittest.main()
