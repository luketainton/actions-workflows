# Images, versions, and releases

These reusable workflows are called with `jobs.<job_id>.uses`. Choose the
corresponding generated `.github/workflows/`, `.gitea/workflows/`, or
`.forgejo/workflows/` path and a suitable repository ref. Check platform action
compatibility and grant required token permissions in the caller. Source files
are authoritative for the exact action versions and behavior.

## Container images

`build-push-docker.yml` checks out the required `release` ref, builds an image,
and pushes semver-derived tags to both the supplied `registry` and GHCR. Its
required inputs are `release`, `registry`, `actions_username`, and
`ghcr_username`; it requires `ACTIONS_TOKEN` and `GHCR_TOKEN` secrets. The
runner needs Docker and access to both registries. The workflow attempts to
configure the supplied registry as insecure and continues if that setup fails.
It uses `GITEA_OUTPUT` in a shell step, so compatibility with the target runner
is required even when its context expressions have been converted.

`build-push-attest-docker.yml` takes the required `release` ref, pushes
`ghcr.io/<repository>:latest` and `:<release>`, and generates a provenance
attestation. It exposes a `success` output after the steps succeed. It uses
`GITHUB_TOKEN` and requests package write, contents read, attestation write, and
OIDC token write permissions. The registry and attestation actions are GitHub
specific; confirm runner support before calling a generated copy elsewhere.

## Changelogs and releases

| Workflow | Inputs / secrets | Behavior and outputs |
| --- | --- | --- |
| `conventional-commit` | Required `commit_message`; `PACKAGES_REGISTRY_URL` variable | Passes text to the registry-hosted conventional commits check action. |
| `changelog` | None declared | Calculates a conventional-commit version and changelog without creating a tag; outputs `release_name` and `changelog`. |
| `release-with-tag` | None declared | Calculates a version and changelog and asks the changelog action to create a tag; outputs `tag_name` and `changelog`. |
| `create-release` | GitHub: no declared inputs or secrets; Gitea: required `ACTIONS_TOKEN` | GitHub creates a tag and release and exposes `release_name` and `success`; Gitea computes the next version, calls its release action, and exposes `release_name`. There is no Forgejo source for this workflow. |
| `create-release-preexisting-tag` | Required `tag` and `ACTIONS_TOKEN`; optional `body` | Calls the Gitea-hosted release action for the supplied tag. |

The changelog and release flows inspect commits since the latest tag; provision
an existing tag and full history. The shared changelog flows and the Gitea
release variant use Gitea-specific output environment variables and actions;
generated context names alone do not make them portable to every runner.
GitHub release creation uses `GITHUB_TOKEN` and needs permission to push a tag
and create a release. Consult the exact platform source before configuring the
caller, including its credentials and action availability.
