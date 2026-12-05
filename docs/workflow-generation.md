# Workflow generation

Canonical workflow sources are `.yaml` files under `workflows/shared/` and
`workflows/<platform>/`. The generator processes shared sources first, then the
platform directory, so a platform file with the same name overrides the shared
file. GitHub and Gitea each provide their own Python CI and release creation
workflows; Forgejo currently has no platform-specific workflow source.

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
URLs, and other text are preserved. Use explicit expression delimiters for
context references in `if` conditions as well. This conversion does not change
shell environment variables, action references, APIs, or platform-specific
permissions; review those separately for compatibility.

After generation, inspect the diff and run the generator tests described in the
[maintenance guide](maintenance.md). Both extensions should have the same body
and warning header. Update affected workflow guides and caller examples when
changing a workflow's interface.
