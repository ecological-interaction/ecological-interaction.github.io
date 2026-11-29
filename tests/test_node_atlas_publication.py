"""Ensure the Atlas is pinned, verbatim and fails closed without touching its source."""
import importlib.util
import os
from pathlib import Path
import unittest
from unittest.mock import patch

from mkdocs.config import load_config
from mkdocs.exceptions import ConfigurationError
from mkdocs.structure.files import File, Files

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('atlas_publication_test', ROOT / 'scripts/node_atlas_publication.py')
p = importlib.util.module_from_spec(spec)
spec.loader.exec_module(p)


class NodeAtlasPublicationTests(unittest.TestCase):
    def setUp(self):
        self.source = Path(os.environ.get('NODE_ATLAS_SOURCE', str(ROOT.parent / 'ecological-node-atlas')))
        self.data = p.manifest()

    def test_pinned_map_assets_registry_and_notebooks_are_complete(self):
        config = load_config(str(ROOT / 'mkdocs.yml'))
        config.plugins._current_plugin = 'node-atlas-test'
        files = Files([File('index.md', config.docs_dir, config.site_dir, True)])
        output = p.on_files(files, config)
        self.assertEqual({f.src_uri for f in output}, set(p.EXPECTED.values()))
        for item in self.data['files']:
            content = output.get_file_from_path(item['page']).content_bytes
            self.assertEqual(content, p.read_file(self.source, self.data['commit'], item))
        self.assertIn('assets/regional-atlas/ne_10m_land_display.geojson', p.EXPECTED.values())
        self.assertEqual(len([n for n in p.EXPECTED if n.startswith('docs/notebooks/')]), 3)

    def test_checksum_failure_does_not_fall_back_to_working_tree(self):
        item = dict(self.data['files'][0], sha256='0' * 64)
        with self.assertRaises(ConfigurationError):
            p.read_file(self.source, self.data['commit'], item)
        with self.assertRaises(ConfigurationError):
            p.read_file(self.source, '0' * 40, self.data['files'][0])

    def test_hosted_build_requires_explicit_source_and_about_regenerates(self):
        config = load_config(str(ROOT / 'mkdocs.yml'))
        config.plugins._current_plugin = 'node-atlas-test'
        with patch.dict(os.environ, {'GITHUB_ACTIONS': 'true', 'NODE_ATLAS_SOURCE': ''}):
            with self.assertRaises(ConfigurationError):
                p.on_files(Files([]), config)
        generator = (ROOT / 'scripts/landing/render_landing.py').read_text()
        self.assertIn("REPOSITORY/'docs/about/index.md'", generator)
        self.assertNotIn("REPOSITORY/'docs/index.md'", generator)
