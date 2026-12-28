import sys
import tempfile
import unittest
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
from validate import load, validate_manifest


class ManifestValidationTest(unittest.TestCase):
    def setUp(self):
        self.manifest = load(ROOT / 'solutions/ai/demo-web/manifest.yaml')
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.path = Path(directory.name) / 'manifest.yaml'

    def validate(self):
        self.path.write_text(yaml.safe_dump(self.manifest), encoding='utf-8')
        return validate_manifest(self.path)

    def test_accepts_both_schema_sites(self):
        for site in ('international', 'china'):
            with self.subTest(site=site):
                self.manifest['spec']['defaultSite'] = site
                self.assertEqual(self.validate(), [])

    def test_default_site_is_optional(self):
        del self.manifest['spec']['defaultSite']
        self.assertEqual(self.validate(), [])

    def test_rejects_an_unsupported_site(self):
        self.manifest['spec']['defaultSite'] = 'unsupported'
        self.assertEqual(self.validate(), [f'{self.path}: defaultSite must be international or china'])

    def test_rejects_malformed_yaml(self):
        self.path.write_text('spec: [', encoding='utf-8')
        self.assertIn('invalid YAML', validate_manifest(self.path)[0])

    def test_rejects_a_yaml_document_without_a_mapping(self):
        self.path.write_text('- example', encoding='utf-8')
        self.assertEqual(validate_manifest(self.path), [f'{self.path}: expected a manifest mapping'])
