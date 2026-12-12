# Actions workflows documentation

This repository publishes reusable workflows for GitHub Actions, Gitea Actions,
and Forgejo Actions. Consumers call the generated workflow file from their own
workflow with `jobs.<job_id>.uses`; their workflow supplies triggers, inputs,
secrets, and permissions. Use a tag or commit instead of `main` when a stable
version is needed. Platform runner capabilities, action compatibility, registry
access, and credentials must also match the selected workflow.

## Workflow guides

| Workflow | Guide | Purpose |
| --- | --- | --- |
| `ci-python-unified` | [Python CI](ci-python-unified.md) | Lint, format, test, coverage, optional audit, image build, OpenSpec validation and Qualor. |
| `qualor-scan` | [Python CI: standalone Qualor scan](ci-python-unified.md#standalone-qualor-scan) | Run Qualor for any language. |
| `osv-scanner-pr` | [OSV-Scanner PR scan](osv-scanner.md) | Compare OSV vulnerability scans of a pull request's base and head on Gitea. |
| `osv-scanner-full` | [OSV-Scanner full scan](osv-scanner-full.md) | Scan a full repository revision on pushes, schedules, or release tags. |
| `docker-compose-deploy`, `docker-compose-remove` | [Compose deployment and removal](compose-deployment.md) | Deploy or remove a remote Compose stack. |
| `docker-compose-validate` | [Compose validation](docker-compose-validate.md) | Validate a Compose manifest without starting containers. |
| `build-push-docker`, `build-push-attest-docker` | [Images and releases](images-and-releases.md) | Build, publish, and optionally attest container images. |
| `changelog`, `release-with-tag`, `create-release`, `create-release-preexisting-tag`, `conventional-commit` | [Images and releases](images-and-releases.md) | Validate commit text, calculate versions, and create releases. |

The available files differ by platform: GitHub has a platform-specific Python CI
variant; Gitea and Forgejo use the shared version. GitHub and Gitea have
platform-specific release creation variants. The presence of a shared file in a platform directory
does not guarantee that every referenced action, shell environment variable, or
external service supports that platform. Check the workflow source and the
relevant guide before calling it.

## Maintaining this repository

[Workflow generation](workflow-generation.md) explains canonical sources,
platform overrides, discovery directories, and regeneration. The
[maintenance guide](maintenance.md) covers tests, OpenSpec, and Renovate.
Canonical `.yaml` files under `workflows/` are the source of truth for workflow
inputs, defaults, permissions and action versions.
