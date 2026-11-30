"""Ensure the Atlas is pinned, verbatim and fails closed without touching its source."""
import importlib.util
import json
import math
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

    def contents(self):
        return {item['page']: p.read_file(self.source, self.data['commit'], item)
                for item in self.data['files']}

    def test_greater_bay_area_geometry_and_provenance_are_published_verbatim(self):
        content = self.contents()
        prefix = 'assets/regional-atlas/boundaries/rn-0002/'
        self.assertEqual({name.removeprefix(prefix) for name in content if name.startswith(prefix)}, {
            'DATA-LICENCE.txt', 'boundary_display.geojson', 'boundary_silhouette-outline.svg',
            'boundary_silhouette.svg', 'provenance.json',
        })
        geometry = json.loads(content[prefix + 'boundary_display.geojson'])['features'][0]['geometry']
        self.assertEqual(geometry['type'], 'MultiPolygon')
        self.assertEqual(len(geometry['coordinates']), 103)
        points = []
        for polygon in geometry['coordinates']:
            for ring in polygon:
                self.assertGreaterEqual(len(ring), 4)
                self.assertEqual(ring[0], ring[-1])
                for x, y in ring:
                    self.assertTrue(math.isfinite(x) and math.isfinite(y))
                    self.assertTrue(-180 <= x <= 180 and -90 <= y <= 90)
                    points.append((x, y))
        bounds = [min(x for x, y in points), min(y for x, y in points),
                  max(x for x, y in points), max(y for x, y in points)]
        provenance = json.loads(content[prefix + 'provenance.json'])
        self.assertEqual(bounds, provenance['validation']['bbox'])
        self.assertEqual(len({c['relation'] for c in provenance['components']}), 11)
        self.assertTrue(all(len(c['snapshot_sha256']) == 64 for c in provenance['components']))
        registry = json.loads(content['assets/regional-atlas/registry.json'])
        node = next(n for n in registry['nodes'] if n['id'] == 'RN-0002')
        boundary = next(b for b in node['boundaries'] if b['id'] == node['primaryBoundaryId'])
        self.assertEqual(boundary['bounds'], bounds)

    def test_odbl_attribution_and_boundary_licence_are_retained(self):
        content = self.contents()
        notice = content['assets/regional-atlas/boundaries/rn-0002/DATA-LICENCE.txt'].decode()
        self.assertIn('OpenStreetMap contributors', notice)
        self.assertIn('https://opendatacommons.org/licenses/odbl/1-0/', notice)
        self.assertIn('modified', notice)
        for name in ['index.md', 'assets/regional-atlas/ATTRIBUTION.txt']:
            self.assertIn('OpenStreetMap contributors', content[name].decode())
            self.assertIn('ODbL 1.0', content[name].decode())

    def test_douro_stays_placeholder_and_no_restricted_assets_are_allowed(self):
        content = self.contents()
        node = next(n for n in json.loads(content['assets/regional-atlas/registry.json'])['nodes']
                    if n['id'] == 'RN-0003')
        for boundary in node['boundaries']:
            self.assertIsNone(boundary['geojsonPath'])
            self.assertIsNone(boundary['silhouettePath'])
        for name in content:
            self.assertNotIn('boundaries/rn-0003/', name)
            self.assertNotIn('research-only', name)
            self.assertNotIn('ivdp', name.lower())
        self.assertNotIn('Local research preview', content['index.md'].decode())

    def test_manifest_rejects_extra_or_substituted_geographical_assets(self):
        for mode in ['extra', 'substituted']:
            data = json.loads(json.dumps(self.data))
            restricted = dict(data['files'][0], source='docs/assets/regional-atlas/boundaries/rn-0003/boundary_display.geojson',
                              page='assets/regional-atlas/boundaries/rn-0003/boundary_display.geojson')
            if mode == 'extra':
                data['files'].append(restricted)
            else:
                data['files'][0] = restricted
            with self.subTest(mode=mode), patch.object(p.json, 'loads', return_value=data):
                with self.assertRaises(ConfigurationError):
                    p.manifest()

    def test_hosted_build_requires_explicit_source_and_about_regenerates(self):
        config = load_config(str(ROOT / 'mkdocs.yml'))
        config.plugins._current_plugin = 'node-atlas-test'
        with patch.dict(os.environ, {'GITHUB_ACTIONS': 'true', 'NODE_ATLAS_SOURCE': ''}):
            with self.assertRaises(ConfigurationError):
                p.on_files(Files([]), config)
        generator = (ROOT / 'scripts/landing/render_landing.py').read_text()
        self.assertIn("REPOSITORY/'docs/about/index.md'", generator)
        self.assertNotIn("REPOSITORY/'docs/index.md'", generator)
