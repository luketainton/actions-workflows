# OSV-Scanner pull request scan

Use the Gitea reusable workflow to compare vulnerabilities on a pull request's target branch with the pull request head. The check fails when the pull request introduces vulnerabilities, or when either scan fails before producing results.

The workflow does not upload SARIF to a code-scanning dashboard. Gitea does not support GitHub's `security-events` permission or Code Scanning upload action. OSV-Scanner's comparison is printed in the workflow log; `results.sarif` is also written in the job workspace.

## Caller workflow

Save this as `.gitea/workflows/osv-scanner.yaml` in the consuming repository:

```yaml
name: OSV-Scanner pull request scan

on:
  pull_request:
    branches: [main]

jobs:
  osv-scan:
    uses: actions/actions-workflows/.gitea/workflows/osv-scanner-pr.yaml@main
    with:
      base-ref: ${{ gitea.event.pull_request.base.ref }}
      head-sha: ${{ gitea.event.pull_request.head.sha }}
```

Change `main` in the trigger to the target branch you want scanned. Pin the reusable workflow to a release tag or commit SHA when one is available.

## Inputs

- `base-ref` and `head-sha` are required and should come from the pull request event as shown above.
- `scan-args` defaults to recursive scanning from the repository root. Pass one scanner argument per line to customize it.
- `fail-on-vuln` defaults to `true`; set it to `false` to report findings without failing for newly introduced vulnerabilities.

The Gitea runner must be able to fetch the target branch and pull Docker actions from GHCR. The workflow uses OSV-Scanner's Docker actions and does not require a GitHub token.
