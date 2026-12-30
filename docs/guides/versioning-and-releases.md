# Versioning and releases

`bond-a_view_to_a_kill` uses calendar versions (`YYYY.MM.DD[.N]`) for new development.
The development version is `2026.12.30`. Align the package metadata, runtime,
citation, catalog and manuscript version with the planned changelog heading.
Keep the original manuscript date. Add the actual release date to the
citation and changelog only on release. Preserve the existing release notes,
dependency pins and archive permissions.

Check the current version with `python scripts/check_versioning.py --root .`.

Keep an `Unreleased` section in `CHANGELOG.md`. Before a release, run the checks in [../verification.md](../verification.md), update the release note under `docs/releases/`, and tag only with maintainer authorization. Never move or delete tags or minted DOIs; DOI/Zenodo actions require explicit maintainer approval.
