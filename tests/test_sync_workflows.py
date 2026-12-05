"""Tests for platform-specific expression generation."""
import importlib.util
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("sync_workflows", ROOT / "scripts/sync-workflows.py")
sync = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(sync)


class PlatformContextTests(unittest.TestCase):
    def test_contexts_and_literals(self):
        source = """url: https://github.com/example/action
value: ${{ github.event.pull_request.title || gitea['event'] || forgejo.repository }}
if: ${{ github.event_name == 'github.event' && contains('it''s gitea.token }}', github.ref) }}
property: ${{ inputs.github.value }}
    uses: ./.forgejo/workflows/qualor-scan.yml
"""
        for platform in sync.TARGETS:
            with self.subTest(platform=platform):
                result = sync.platform_contexts(source, platform)
                self.assertIn(f"{platform}.event.pull_request.title || {platform}['event'] || {platform}.repository", result)
                self.assertIn(f"{platform}.event_name == 'github.event'", result)
                self.assertIn("contains('it''s gitea.token }}'", result)
                self.assertIn("inputs.github.value", result)
                self.assertIn("https://github.com/example/action", result)
                self.assertIn(f"uses: ./.{platform}/workflows/qualor-scan.yml", result)

    def test_generated_files_match_sources(self):
        for platform, target in sync.TARGETS.items():
            sources = {}
            for directory in (ROOT / 'workflows/shared', ROOT / 'workflows' / platform):
                sources.update({p.name: p for p in directory.glob('*.yaml')})
            for name, source in sources.items():
                with self.subTest(platform=platform, workflow=name):
                    expected = sync.HEADER + sync.platform_contexts(source.read_text(), platform)
                    self.assertEqual((target / name).read_text(), expected)
                    self.assertEqual((target / (source.stem + '.yml')).read_text(), expected)


if __name__ == '__main__':
    unittest.main()
