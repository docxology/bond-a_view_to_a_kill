# Changelog

All notable changes to `bond-a_view_to_a_kill` are documented here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and the version scheme
declared in `pyproject.toml`.

## [Unreleased]

## [2026.12.30] (planned)

### Changed

- Use calendar versions for development and keep the original manuscript date.
- Separate the Template review plan from the full native declarations in `data/`.
- Refresh the API reference and check the development version against the citation and catalog records.

### Fixed

- Read the first manuscript author from the selected configuration, correct the results table count, and move completed work out of the backlog.
- Include the `bond-api` README’s linked `TODO.md` in the vendor copy and its checks. The new upstream pin preserves all previously copied files.

## [0.1.0] - 2026-12-26

### Added

- Public-repository standard surfaces: `docs/` documentation tree, task guides,
  manuscript configuration alignment, API reference, verification guide,
  citation/release metadata, and repository-local standard check scripts.
- Continuous integration standard-compliance checks alongside the project's own
  test gates.
