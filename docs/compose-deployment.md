# Shared Compose deployment and removal

The Gitea reusable workflows `docker-compose-deploy.yml` and
`docker-compose-remove.yml` centralise SSH operations while callers retain their
triggers, path filters and any prerequisite jobs.

Callers use `secrets: inherit` so the called workflow receives the caller's
organisation/repository deployment credentials and application `DC_*` secrets.
The caller's variables provide the organisation directory roots and `DC_*`
configuration. The deployment `.env` contains only `DC_*` values and the three
`PROJECT_*` values; secrets override variables with the same name.

| Input | Default | Meaning |
| --- | --- | --- |
| `onepassword-enabled` (deploy) | `false` | Resolve Compose references from `REPO_ONEPASSWORD_REFERENCES` before generating `.env`. |
| `onepassword-token-secret` (deploy) | `ONEPASSWORD_SERVICE_ACCOUNT_TOKEN` | Name of the inherited secret holding the service account token. |
| `project-directory` | empty | Full deployment path; otherwise `ACTIVE_PROJECT_DIR/<repo>` or `/home/<DEPLOY_USERNAME>/<repo>`. |
| `data-directory` | empty | Full data path; otherwise `ACTIVE_PROJECT_DATA_DIR/<repo>` or `PROJECT_DATA_DIR/<repo>`. |
| `docker-executable` | `docker` | One Docker executable name/path on the remote host. NAS callers can use `/usr/local/bin/docker`. |
| `ssh-auth` | `key` | `key` uses `DEPLOY_SSHKEY`; `password` uses `DEPLOY_PASSWORD`. Only the selected credential is sent to SSH/SCP. |
| `notifications` | `true` | Pushover start and completion notifications. Completion runs even after failure. |
| `dry-run` | `false` | Prepare paths/commands and, for deployment, check out the repo and generate `.env`. Skip all SSH, SCP and notifications. |
| `source-files` (deploy) | `./compose.yaml,./.env` | Comma-separated paths passed to SCP. Include extra application/configuration files here. |
| `force-recreate` (deploy) | `false` | Append `--force-recreate` to `up --detach`. |
| `remove-orphans` (deploy) | `false` | Append `--remove-orphans` to `up --detach`. |
| `create-data-directory` (deploy) | `false` | Create the data directory on the remote host as well as the deployment directory. |
| `approval-required` (deploy) | `false` | After pulling images, require an approval before any pre-deployment script or Compose startup. Denial or timeout fails deployment. |
| `approval-approvers` (deploy) | `luke` | Comma-separated permitted approvers; one approval is required. |
| `approval-title` / `approval-body` (deploy) | Generic deployment message | Customise the approval issue title and instructions. |
| `build` (deploy) | `false` | Append `--build` to Compose startup. |
| `replace-project-directory` (deploy) | `false` | Remove the validated deployment directory before recreating it and uploading files. Persistent data must remain outside it. |
| `before-upload` (deploy) | empty | Trusted host shell commands, run inside the deployment directory before uploading files. |
| `before-deploy` (deploy) | empty | Trusted host shell commands, run inside the deployment directory after image pull/approval and before Compose startup. |

Required secrets are `DEPLOY_HOST`, `DEPLOY_USERNAME` and `DEPLOY_PORT`, plus the
credential selected by `ssh-auth`. Notifications require `PUSHOVER_APP_TOKEN`
and `PUSHOVER_USER_TOKEN`. `dry-run` still validates that an SSH credential is
present but never connects to the host. It generates a credential-bearing `.env`
inside the job workspace; this file must never be logged or uploaded as an artifact.

Deployment uploads files, always runs `docker compose pull` on the host, optionally
waits for approval, runs `before-deploy`, then invokes
`docker compose --env-file .env up --detach` with the chosen flags. A failed pull
stops deployment before approval or startup. Build-only services without an
image are left for the build step by Compose. Approval uses the existing manual
approval action with the caller's API URL and token, one required approval,
denial as failure and a 60-minute timeout. Dry-run skips pull and approval along
with all other host operations; local validation uses the runner's Docker CLI,
independently of the remote `docker-executable` setting.

Removal invokes `down`, then deletes the deployment directory only if
shutdown succeeds. Neither operation adds `--volumes`. Removal does not archive
or delete the persistent data directory. Paths must be absolute and contain no
traversal or newlines; the deployment directory must end with the repository
name, and persistent data must be outside that deployment tree.

Example DS1 deployment caller:

```yaml
jobs:
  deploy:
    uses: repos/actions-workflows/.gitea/workflows/docker-compose-deploy.yml@main
    with:
      data-directory: ${{ vars.ACTIVE_PROJECT_DATA_DIR }}/${{ gitea.event.repository.name }}
      source-files: ./compose.yaml,./app.py,./.env
      force-recreate: true
      remove-orphans: true
    secrets: inherit
```

Keep application tests as a preceding job with `needs: verify` on the caller.
Keep removal under `workflow_dispatch`. Do not put a removal call on PR or push
events unless `dry-run: true` is explicitly set for a deliberate integration test.
For n8n, set `approval-required: true` and supply the instruction to stop running
workflows in `approval-body`. Yaqcp uses `replace-project-directory`,
`before-deploy: ./util/generate_index.sh` and `build: true`. CrowdSec uses
`before-upload` to replace its copied acquis.d configuration directory. These
scripts are trusted deployment configuration: they execute only on normal
deployment, never during dry-run. No explicit directory inputs are needed when
the organisation defaults already describe the existing paths.

## Optional 1Password secrets

Set the caller's repository Actions variable `REPO_ONEPASSWORD_REFERENCES` to a JSON map of Compose environment names to 1Password field references.

```json
{"DC_DATABASE_PASSWORD":"op://deployment-vault/database/password"}
```

Enable loading in the caller:

```yaml
jobs:
  deploy:
    uses: repos/actions-workflows/.gitea/workflows/docker-compose-deploy.yml@main
    with:
      onepassword-enabled: true
      # Optional: select another inherited token secret by name.
      # onepassword-token-secret: CUSTOM_ONEPASSWORD_TOKEN
    secrets: inherit
```

By default, authentication uses `secrets.ONEPASSWORD_SERVICE_ACCOUNT_TOKEN`.
The token must grant read access to the referenced vaults. With `secrets: inherit`,
the override selects any inherited secret; callers passing secrets explicitly
can instead map their token to `ONEPASSWORD_SERVICE_ACCOUNT_TOKEN`.

The workflow uses `1password/load-secrets-action/configure@v5.0.2` and
`1password/load-secrets-action@v5.0.2` from GitHub. These actions require a runner
that supports Node.js 24. See the
[1Password action documentation](https://www.1password.dev/ci-cd/github-actions).
Compose reads only `DC_*` entries in the mapping. Their resolved values take
precedence over same-name Gitea variables and secrets. For ordinary values, Gitea
secrets still override variables. Move existing `op://` references into the map
before using this workflow version. An unmapped reference stops deployment when
loading is enabled. Loaded values are masked by the action and written to the private
`.env` using the existing literal-value escaping. The service account token is
available to subsequent job steps, but is not included in the deployed `.env`.

When enabled, missing authentication or failed secret retrieval stops deployment
before upload. With no references, both 1Password actions are skipped. Dry-run
also retrieves secrets when enabled so local Compose validation uses the resolved
values; it still performs no host operations. With loading disabled, `op://`
values remain literal and no 1Password action runs.

Run `python3 -m unittest discover -s tests -p test_compose_deployment.py` to check
path resolution, flags, literal environment values, dry-run gates, and removal
failure handling. The environment round-trip test requires a Compose CLI.

## Optional Infisical secrets

Set `infisical-enabled: true` and choose `infisical-auth: oidc` (the default)
or `universal`. Supply `infisical-project-slug` and `infisical-env-slug`.
For OIDC, supply `infisical-identity-id` and grant the calling job
`id-token: write` and `contents: read`. The runner must actually support OIDC
and the Infisical identity must trust its issuer, subject and audience; Gitea or
Forgejo runners without an OIDC token provider need Universal Auth. For Universal
Auth, pass `INFISICAL_CLIENT_ID` and `INFISICAL_CLIENT_SECRET` as inherited or
explicitly mapped Actions secrets. Configure the identity's project access in
Infisical. See [Infisical's setup guide](https://infisical.com/docs/integrations/cicd/githubactions).

```yaml
jobs:
  deploy:
    permissions:
      contents: read
      id-token: write
    uses: repos/actions-workflows/.gitea/workflows/docker-compose-deploy.yml@main
    with:
      infisical-enabled: true
      infisical-auth: oidc
      infisical-project-slug: my-project
      infisical-env-slug: prod
      infisical-identity-id: ${{ vars.INFISICAL_IDENTITY_ID }}
      # infisical-domain: https://infisical.example.com
      # infisical-secret-path: /services/my-app
      # infisical-oidc-audience: custom-audience
    secrets: inherit
```

Use the appropriate reusable workflow path for your platform. The optional
`infisical-domain` defaults to `https://app.infisical.com`,
`infisical-secret-path` to `/`, and `infisical-oidc-audience` to the action's
default. The action fetches secrets into the job environment. Only names starting
with `DC_` are added to the deployed `.env`; they override same-name caller
variables and secrets. Use a dedicated Infisical folder containing only trusted
job environment variable names. Infisical and 1Password cannot both be enabled.
Retrieval also runs in dry-run mode, and authentication or retrieval errors stop
before deployment. No live Infisical connection is tested by the unit suite.
