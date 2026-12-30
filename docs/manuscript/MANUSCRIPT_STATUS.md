# Manuscript Status — a_view_to_a_kill (ZORIN)

Repo type: PROJECT BOND film mission package (`a_view_to_a_kill` 2026.12.30 — a
deterministic mission-software package for *A View to a Kill* (1985), mission
codename **ZORIN**; Python).

Manuscript title: *A View to a Kill: ZORIN — Special-Agent Mission Software*.

## Current record

The maintained manuscript source is this directory, `docs/manuscript/`, moved
from the repository root `manuscript/` on 2026-12-11. At revision
`0763bce4b82420007fb2f0102f10a6f7a7cbf0f4` it held 18 tracked files, including
this status page and the
numbered sections `00_abstract.md` through `99_references.md`, `config.yaml`
(paper identity and the parameters the code reads), `references.bib`,
`preamble.md`, `config.yaml.example`, `layer_contract.yaml`, and the
render/editing guides `README.md`, `AGENTS.md`, and `SYNTAX.md`. It is a
technical report on the package's six deterministic models and their measured
outputs, not a publication edition.

## Location

`docs/manuscript/` — canonical and maintained. The data-role counterpart is the
generated render tree `output/manuscript/`, which is git-ignored output and
never a source copy; this repository has no `_template_resources/` fixture.

## Evidence boundary

The report is derived from this package's own deterministic computation: every
measured number in the sections is a `{{TOKEN}}` produced by
`src/a_view_to_a_kill/manuscript_variables.py` from `docs/manuscript/config.yaml`
plus the mission run, and resolved by `scripts/z_generate_manuscript_variables.py`
into `output/manuscript/`. No external dataset, survey, or independent
experiment is reported. The evidence for this record is the tracked
`docs/manuscript/` tree and `CITATION.cff` at the revision above; the package's
tests, not this record, are the authority on whether those numbers regenerate.

## Publication boundary

Unpublished and unsubmitted. The citation metadata declares the software
package; no DOI, target venue, edition, or archive record is declared for this
manuscript. Record the edition, venue, and source manifest here before adding
publication sources.
