#!/usr/bin/env python3
"""Copy shared and platform-specific workflows into discovery directories."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TARGETS = {
    "github": ROOT / ".github/workflows",
    "gitea": ROOT / ".gitea/workflows",
    "forgejo": ROOT / ".forgejo/workflows",
}
HEADER = "# GENERATED FILE: Do not modify directly. Edit the canonical file under workflows/ and run scripts/sync-workflows.py.\n"


def main() -> None:
    for platform, target in TARGETS.items():
        source = ROOT / "workflows" / platform
        shared = ROOT / "workflows" / "shared"
        target.mkdir(parents=True, exist_ok=True)
        expected = set()
        for directory in (shared, source):
            for workflow in sorted(directory.iterdir()):
                if not workflow.is_file() or workflow.suffix.lower() != ".yaml":
                    continue
                expected.add(workflow.name)
                content = workflow.read_text(encoding="utf-8")
                generated_content = HEADER + content
                (target / workflow.name).write_text(generated_content, encoding="utf-8")
                (target / f"{workflow.stem}.yml").write_text(generated_content, encoding="utf-8")
                expected.add(f"{workflow.stem}.yml")
        for generated in target.iterdir():
            if generated.is_file() and generated.name not in expected:
                generated.unlink()


if __name__ == "__main__":
    main()
