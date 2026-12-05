#!/usr/bin/env python3
"""Copy shared and platform-specific workflows into discovery directories."""
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
TARGETS = {
    "github": ROOT / ".github/workflows",
    "gitea": ROOT / ".gitea/workflows",
    "forgejo": ROOT / ".forgejo/workflows",
}
HEADER = "# GENERATED FILE: Do not modify directly. Edit the canonical file under workflows/ and run scripts/sync-workflows.py.\n"


# Actions expressions use single-quoted strings, with doubled quotes as escapes.
EXPRESSION = re.compile(r"\$\{\{(?:'(?:[^']|'')*'|[^'])*?\}\}", re.DOTALL)
EXPRESSION_TOKEN = re.compile(
    r"'(?:[^']|'')*'|(?<![\w.])(?:github|gitea|forgejo)(?=\s*[.\[])"
)
LOCAL_WORKFLOW = re.compile(
    r"^( {4}uses:\s*\./\.)(?:github|gitea|forgejo)(/workflows/[^\s#]+)", re.MULTILINE
)


def platform_contexts(content: str, platform: str) -> str:
    """Adapt expression contexts and local reusable workflow paths."""
    def rewrite_expression(match: re.Match[str]) -> str:
        return EXPRESSION_TOKEN.sub(
            lambda token: token.group() if token.group().startswith("'") else platform,
            match.group(),
        )

    content = EXPRESSION.sub(rewrite_expression, content)
    return LOCAL_WORKFLOW.sub(lambda match: f"{match[1]}{platform}{match[2]}", content)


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
                generated_content = HEADER + platform_contexts(content, platform)
                (target / workflow.name).write_text(generated_content, encoding="utf-8")
                (target / f"{workflow.stem}.yml").write_text(generated_content, encoding="utf-8")
                expected.add(f"{workflow.stem}.yml")
        for generated in target.iterdir():
            if generated.is_file() and generated.name not in expected:
                generated.unlink()


if __name__ == "__main__":
    main()
