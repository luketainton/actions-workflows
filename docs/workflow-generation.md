# Workflow generation

Canonical workflow sources are `.yaml` files under `workflows/shared/` and
`workflows/<platform>/`. The generator processes shared sources first, then the
platform directory, so a platform file with the same name overrides the shared
file. Gitea and Forgejo use the shared Python CI workflow; GitHub overrides it
with its own variant. GitHub and Gitea have platform-specific release workflows.

Run from the repository root after changing a canonical workflow:

```sh
python3 scripts/sync-workflows.py
```

The script writes the resulting workflows to `.github/workflows/`,
`.gitea/workflows/`, and `.forgejo/workflows/`. Each source is written with both
`.yaml` and `.yml` extensions and a generated-file warning. It removes stale
files in those target directories. Do not edit generated copies directly or
store unrelated files there. Keep `.gitkeep` in a source directory instead.

Write platform context references inside `${{ ... }}` expressions in canonical
workflows. The generator changes `github`, `gitea`, and `forgejo` context roots
in these expressions to match the target platform. Expression string literals,
URLs, and other text are preserved. Local reusable workflow `uses` paths are
also adapted to the target platform's discovery directory. Use explicit expression delimiters for
context references in `if` conditions as well. This conversion does not change
shell environment variables, external action references, APIs, or platform-specific
permissions; review those separately for compatibility.

After generation, inspect the diff and run the generator tests described in the
[maintenance guide](maintenance.md). Both extensions should have the same body
and warning header. Update affected workflow guides and caller examples when
changing a workflow's interface.
