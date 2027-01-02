"""Tests for ref selection in the reusable Qualor workflow."""
import os
from pathlib import Path
import subprocess
import tempfile
import textwrap
import unittest

ROOT = Path(__file__).resolve().parents[1]


def argument_builder():
    workflow = (ROOT / "workflows/shared/qualor-scan.yaml").read_text()
    block = workflow.split("      - name: Prepare Qualor scan arguments\n", 1)[1]
    block = block.split("        run: |\n", 1)[1].split("\n      - name:", 1)[0]
    return textwrap.dedent(block)


class QualorRefTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.repo = Path(self.temp.name)
        subprocess.run(
            ["git", "init", "--quiet", "--initial-branch=main"],
            cwd=self.repo,
            check=True,
        )
        subprocess.run(["git", "config", "user.name", "Test"], cwd=self.repo, check=True)
        subprocess.run(["git", "config", "user.email", "test@example.invalid"], cwd=self.repo, check=True)
        subprocess.run(["git", "config", "commit.gpgsign", "false"], cwd=self.repo, check=True)
        subprocess.run(["git", "commit", "--allow-empty", "-m", "baseline"], cwd=self.repo, check=True)
        subprocess.run(["git", "tag", "v1.2.3"], cwd=self.repo, check=True)
        subprocess.run(["git", "branch", "shared"], cwd=self.repo, check=True)
        subprocess.run(["git", "tag", "shared"], cwd=self.repo, check=True)
        subprocess.run(["git", "branch", "release+2027.01"], cwd=self.repo, check=True)
        subprocess.run(
            ["git", "update-ref", "refs/remotes/origin/feature/user@example.com", "HEAD"],
            cwd=self.repo,
            check=True,
        )
        self.sha = subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=self.repo, text=True
        ).strip()
        subprocess.run(["git", "tag", self.sha], cwd=self.repo, check=True)
        self.output = self.repo / "workflow-output"
        self.script = argument_builder()

    def run_builder(self, ref="", event_ref="refs/heads/main", event_ref_name="main", head_ref="", pr_number="", base_ref="main"):
        self.output.write_text("")
        env = {
            **os.environ,
            "REQUESTED_REF": ref,
            "EVENT_REF": event_ref,
            "EVENT_REF_NAME": event_ref_name,
            "HEAD_REF": head_ref,
            "PR_NUMBER": pr_number,
            "BASE_REF": base_ref,
            "GITHUB_OUTPUT": str(self.output),
        }
        result = subprocess.run(
            ["bash", "-e", "-o", "pipefail", "-c", self.script],
            cwd=self.repo,
            env=env,
            capture_output=True,
            text=True,
        )
        values = dict(
            line.split("=", 1)
            for line in self.output.read_text().splitlines()
            if "=" in line
        )
        return result, values

    def test_short_tag_and_branch_metadata(self):
        result, values = self.run_builder(ref="v1.2.3")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(values, {"args": "--tag v1.2.3", "wait": "false"})

        result, values = self.run_builder(ref="release+2027.01")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(values, {"args": "--branch release+2027.01", "wait": "true"})

    def test_remote_branch_ref_with_at_sign(self):
        result, values = self.run_builder(ref="feature/user@example.com")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(values["args"], "--branch feature/user@example.com")

    def test_ambiguous_short_ref_fails(self):
        result, _ = self.run_builder(ref="shared")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("matches both a tag and a branch", result.stderr)

    def test_full_object_id_does_not_infer_tag_metadata(self):
        result, values = self.run_builder(ref=self.sha)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(values, {"args": "", "wait": "true"})

    def test_abbreviated_object_ids_are_rejected(self):
        for length in (4, 6, 8):
            with self.subTest(length=length):
                result, _ = self.run_builder(ref=self.sha[:length])
                self.assertNotEqual(result.returncode, 0)
                self.assertIn("use a full 40- or 64-character object ID", result.stderr)

    def test_default_tag_and_pull_request_metadata(self):
        result, values = self.run_builder(
            event_ref="refs/tags/v1.2.3", event_ref_name="v1.2.3"
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(values, {"args": "--tag v1.2.3", "wait": "false"})

        result, values = self.run_builder(
            event_ref="refs/pull/7/head",
            event_ref_name="7/head",
            head_ref="feature/user@example.com",
            pr_number="7",
            base_ref="release+2027.01",
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(
            values["args"],
            "--branch feature/user@example.com --mr 7 --mr-target release+2027.01",
        )

    def test_explicit_pull_request_ref_has_no_event_mr_arguments(self):
        result, values = self.run_builder(
            ref="refs/pull/7/head",
            event_ref="refs/pull/99/head",
            head_ref="feature",
            pr_number="99",
            base_ref="main",
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(values, {"args": "", "wait": "true"})

    def test_event_allowlist_keeps_schedule_opt_in(self):
        workflow = (ROOT / "workflows/shared/qualor-scan.yaml").read_text()
        condition = workflow.split("    if: >-\n", 1)[1].split("    runs-on:", 1)[0]
        self.assertIn("github.event_name == 'pull_request'", condition)
        self.assertIn("github.event_name == 'push'", condition)
        self.assertIn("github.event_name == 'workflow_dispatch'", condition)
        self.assertIn("github.event_name == 'schedule' && inputs.ref != ''", condition)
        self.assertNotIn("workflow_run", condition)

    def test_scan_steps_fail_closed_when_argument_preparation_fails(self):
        paths = [
            ROOT / 'workflows/shared/qualor-scan.yaml',
            ROOT / 'workflows/gitea/qualor-scan.yaml',
            ROOT / 'workflows/github/qualor-scan.yaml',
            *[ROOT / f'.{platform}/workflows/qualor-scan.{extension}'
              for platform in ('gitea', 'forgejo', 'github')
              for extension in ('yaml', 'yml')],
        ]
        for path in paths:
            with self.subTest(path=path):
                workflow = path.read_text()
                self.assertIn(
                    "if: ${{ success() && steps.qualor-checkout.outcome == 'success' "
                    "&& steps.qualor-scan-arguments.outcome == 'success' }}",
                    workflow,
                )
                self.assertIn(
                    "if: ${{ success() && steps.qualor-checkout.outcome == 'success' "
                    "&& steps.qualor-scan-arguments.outcome == 'success' "
                    "&& steps.qualor-reference.outcome == 'success' }}",
                    workflow,
                )

    def test_explicit_ref_suppresses_event_pull_request_metadata(self):
        result, values = self.run_builder(
            ref="refs/heads/main",
            event_ref="refs/pull/7/head",
            head_ref="feature",
            pr_number="7",
            base_ref="main",
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(values["args"], "--branch main")


if __name__ == "__main__":
    unittest.main()
