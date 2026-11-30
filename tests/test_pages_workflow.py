"""Keep Pages publication gated by a completed, verified build across retries."""
from pathlib import Path
import unittest

import yaml


ROOT = Path(__file__).resolve().parents[1]


class PagesWorkflowTests(unittest.TestCase):
    def setUp(self):
        self.workflow = yaml.load((ROOT / '.github/workflows/deploy.yml').read_text(), Loader=yaml.BaseLoader)
        self.build = self.workflow['jobs']['build']
        self.deploy = self.workflow['jobs']['deploy']

    def test_deployment_waits_for_successful_build(self):
        self.assertEqual(self.deploy['needs'], 'build')
        self.assertNotIn('if', self.deploy)  # Keep the default success gate.
        self.assertEqual(self.workflow['on']['push']['branches'], ['main'])
        self.assertIn('workflow_dispatch', self.workflow['on'])
        self.assertEqual(self.deploy['environment']['name'], 'github-pages')
        self.assertEqual(self.deploy['environment']['url'], '${{ steps.deployment.outputs.page_url }}')

    def test_upload_follows_tests_and_strict_build(self):
        steps = self.build['steps']
        names = [step['name'] for step in steps]
        self.assertLess(names.index('Test publication import'), names.index('Build website'))
        self.assertLess(names.index('Build website'), names.index('Upload website'))
        self.assertEqual(next(s for s in steps if s['name'] == 'Build website')['run'], 'uv run mkdocs build --strict')
        checkout = next(s for s in steps if s['name'] == 'Checkout repository')
        self.assertEqual(checkout['with']['persist-credentials'], 'false')
        self.assertFalse(any(s.get('uses', '').startswith('actions/deploy-pages@') for s in steps))

    def test_artifact_names_distinguish_build_attempts_and_reuse_build_output(self):
        upload = next(s for s in self.build['steps'] if s['name'] == 'Upload website')
        name = upload['with']['name']
        self.assertEqual(name, 'github-pages-${{ github.run_attempt }}')
        self.assertEqual(self.build['outputs']['artifact_name'], name)
        self.assertEqual(upload['with']['path'], 'site')
        deployment = next(s for s in self.deploy['steps'] if s['name'] == 'Deploy website')
        self.assertEqual(deployment['with']['artifact_name'], '${{ needs.build.outputs.artifact_name }}')
        self.assertNotIn('github.run_attempt', str(self.deploy))

    def test_write_permissions_are_confined_to_deployment(self):
        self.assertEqual(self.workflow['permissions'], {'contents': 'read'})
        self.assertNotIn('permissions', self.build)
        self.assertNotIn('environment', self.build)
        self.assertEqual(self.deploy['permissions'], {'pages': 'write', 'id-token': 'write'})
        self.assertEqual([s['uses'] for s in self.deploy['steps']],
                         ['actions/configure-pages@v5', 'actions/deploy-pages@v4'])
