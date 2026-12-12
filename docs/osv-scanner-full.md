# OSV-Scanner full scan

Use the Gitea reusable workflow to scan a complete repository revision. It scans recursively from the repository root by default and fails the job if vulnerabilities are found. Set `fail-on-vuln: false` to report findings without failing the job.

The workflow does not upload SARIF to a code-scanning dashboard, which Gitea does not support. It writes `results.sarif` in the job workspace and reports findings in the job log.

## Caller workflow

Save this as `.gitea/workflows/osv-scanner-full.yaml` in the consuming repository. This example scans on pushes to `main`, on release tags, and every Monday:

```yaml
name: OSV-Scanner full scan

on:
  push:
    branches: [main]
    tags: ['v*']
  schedule:
    - cron: '30 12 * * 1'

jobs:
  osv-scan:
    uses: actions/actions-workflows/.gitea/workflows/osv-scanner-full.yaml@main
```

Use only the trigger events that fit your repository. For a stable reusable workflow reference, use a release tag or commit SHA instead of `main`.

## Inputs

- `scan-args` defaults to recursive scanning from the repository root. Pass one scanner argument per line to customize it.
- `fail-on-vuln` defaults to `true`; set it to `false` to report findings without failing the job.

The Gitea runner must be able to pull the pinned OSV Docker action image from GHCR. The workflow requires no GitHub token.
