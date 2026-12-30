# Maintain the a_view_to_a_kill package

The distribution at this revision is `a_view_to_a_kill` 2026.12.30, with
Python compatibility `>=3.11`. This checkout selects Python 3.14 in [`.python-version`](../.python-version).
[Project metadata](../pyproject.toml) declares the package and compatibility.
[The lockfile](../uv.lock) records resolved dependency versions and sources.

## Dependency provenance

- `bond-api` resolves to the vendored copy at `vendor/bond-api`. Its
  [provenance record](../vendor/bond-api/PROVENANCE.json) identifies the
  source revision and records content digests.

## Continuous integration

The [`Verify` workflow](../.github/workflows/verify.yml) runs tests and the
coverage gate, lint/format/type checks, vendored provenance verification,
strict manuscript generation, and architecture hygiene checks on pushes to
`main` and on pull requests.

Two repository settings are prerequisites and live outside the tracked tree:

- GitHub Actions must be enabled at the repository level; otherwise the
  workflow file is operationally inert.
- Branch protection for `main` must require the `verify` status check before
  merge.

Review both settings when the verification job does not appear on a pull
request.

## Citation and release records

[Citation metadata](../CITATION.cff), [CodeMeta](../codemeta.json), and
[Zenodo metadata](../.zenodo.json) describe this package. Check the
version fields that are present against the project metadata. A repository
metadata file does not establish that a release has been deposited.

For a documentation review, run `git diff --check` and verify the relative
links added by the change against the tracked checkout. These checks
provide evidence about the documentation and package records.
