# Repository maintenance

## Sources and generation

Read [workflow generation](workflow-generation.md) before editing workflow
sources. Generate discovery copies after changes and include the resulting diff.
Platform overrides take precedence over shared files of the same name.

## Tests

Run the standard-library Python tests from the repository root:

```sh
python3 -m unittest discover -s tests
```

`test_sync_workflows.py` checks platform context rewriting and generated copies;
`test_compose_deployment.py` checks deployment and removal helpers; and
`test_openspec_ci.py` checks the inline OpenSpec validation scripts. Compose
round-trip coverage requires a Compose CLI. The OpenSpec test currently expects
13 enabled CI workflow files while the generated layout has four, so its setup
fails until that expectation is reconciled. Run individual suites with
`python3 -m unittest discover -s tests -p 'test_sync_workflows.py'` (substitute
the appropriate filename).

## Specifications and dependency updates

`openspec/specs/` contains current capability specifications for Python CI,
OpenSpec PR validation, and Compose deployment and validation.
`openspec/changes/archive/` records past proposals, designs, and tasks. The
project uses the `spec-driven` schema in `openspec/config.yaml`.

`renovate.json` enables the recommended Renovate configuration, OSV
vulnerability alerts and lockfile maintenance. It labels dependency updates,
auto-merges eligible patch and development-dependency updates, and ignores
`.archive` paths. Consult the configuration for its full rules.
