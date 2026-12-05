# Repository guide

This repository maintains reusable CI and deployment workflows for GitHub Actions, Gitea Actions, and Forgejo Actions. The canonical workflow sources live under `workflows/`; the platform-specific discovery directories are generated copies.

## Workflow layout

- `workflows/shared/*.yaml` contains workflows shared across all three platforms.
- `workflows/github/*.yaml` contains GitHub-specific workflows or variants.
- `workflows/gitea/*.yaml` contains Gitea-specific workflows or variants.
- `workflows/forgejo/*.yaml` is reserved for Forgejo-specific workflows. It currently contains only `.gitkeep`.
- Canonical workflow files use the `.yaml` extension.

## Generated workflow directories

Run `python3 scripts/sync-workflows.py` after changing canonical workflows. The script combines shared workflows with each platform's specific workflows and writes them to:

- `.github/workflows/`
- `.gitea/workflows/`
- `.forgejo/workflows/`

Each canonical `.yaml` source is generated in both `.yaml` and `.yml` form for compatibility. Generated files begin with a warning comment and must not be edited directly. The sync script removes stale files from those target directories, so keep unrelated files such as `.gitkeep` in canonical source directories, not generated targets.

## Making changes

1. Edit or add canonical files under `workflows/` only.
2. Keep truly shared workflows in `workflows/shared/`; put platform-specific workflows or variants in their platform directory.
3. Run `python3 scripts/sync-workflows.py` to regenerate all platform copies.
4. Review the generated diff and confirm both extensions contain the same workflow body and warning header.
5. Update documentation or tests that refer to workflow paths when their examples need to reflect a new canonical or generated location.

## Documentation

- Start with `docs/README.md` to find the relevant workflow and maintenance guides.
- Read the relevant guide and canonical workflow before changing or using a workflow; consult `openspec/specs/` when working on a documented capability.
- Update the affected documentation when workflow behavior, inputs, generated paths, or maintenance procedures change.
