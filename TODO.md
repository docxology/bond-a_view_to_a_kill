# TODO — a_view_to_a_kill (ZORIN)

`a_view_to_a_kill` is the PROJECT BOND film package for *A View to a Kill*
(1985): six pure, deterministic domain models of Max ZORIN's scheme (chip
supply chain, budgeted acquisition, mine flood, valley impact, race analytics,
race market), a metric layer driven by [the manuscript configuration](docs/manuscript/config.yaml),
and the frozen `bond_api.MissionProvider` adapter.

See [the generated counts](docs/_generated/COUNTS.md) for the measured test
total, coverage and manuscript inventory. The [Round-2 record](#round-2-2026-08-06)
explains how C1–C4 and V1–V3 were closed.

## Open work

### Documentation

#### D1 — Keep the suite manuscript in sync with the cover-finance correction

The suite manuscript carries a separate copy of the ZORIN abstract. A future
change to the cover-finance model can leave its figures stale.

**Done when** the suite generates the sibling section from this package's
resolved `output/manuscript/00_abstract.md`, or a suite check compares the two
and fails on divergence.

#### D2 — Align the race-cover plot with its documentation

The module and function docstrings in `src/a_view_to_a_kill/figures/plots.py`
promise win-probability bars. `render_cover` plots only EWMA form ratings.

**Done when** the docstrings describe the plot and `tests/test_figures.py`
checks the chosen behavior. If the figure gains a probability series, compute
it through `race_analytics` and preserve deterministic rendering.

### Toolchain

#### T1 — Recheck the lint and formatting findings from the vendoring audit

The 2026-11-03 audit predates the current Ruff settings. Run the lint and
format commands in [Verification](#verification) with the project's pinned
tools. Review any remaining findings separately from dependency updates,
especially those that could change exception types or subprocess behavior.

**Done when** both checks pass and any necessary exceptions are explained at
the affected lines.

#### T2 — Align the mypy target with the interpreter pin

`pyproject.toml` targets Python 3.12 for mypy while `.python-version` selects
3.14. Check the lockfile and vendored dependency constraints before changing
the type-checking target.

**Done when** mypy targets the pinned interpreter or the project documents a
concrete reason for the difference, and `uv run mypy src/ scripts/` passes.

### Extension

#### E1 — `fab_inoperable_at` is a linear scan over the flood series

`src/a_view_to_a_kill/valley_impact.py:144`. It walks the flood result step by
step, `O(steps)` per fab. Fine at the current horizon (900 s at `dt = 1.0`).
The water-table series is monotone, so a bisection is available.

**Done when:** the horizon grows enough for it to matter *and* a bisection
replaces the scan while `tests/test_valley_impact.py` stays green with
identical outputs. Not worth doing before then.

```bash
uv run pytest tests/test_valley_impact.py -v
```

#### E2 — `optimal_acquisition` is exhaustive `C(n, K)`

`src/a_view_to_a_kill/acquisition.py:99`. Deliberately exhaustive: it is the
correctness oracle for `greedy_acquisition` (line 129). With 3 acquireable
firms this is trivial.

**Done when:** the acquireable set exceeds roughly a dozen firms — then add a
branch-and-bound path for production use and keep the exhaustive path as the
test oracle. Do not replace the exhaustive path.

```bash
uv run pytest tests/test_acquisition.py -v
```

#### E3 — Provenance is recorded inline instead of via `bond-utilities`

`src/a_view_to_a_kill/mission.py:215` constructs `Provenance(...)` directly.
The Q-BRANCH package `bond-utilities` is not yet an installable dependency of
this tree.

**Done when:** `bond-utilities` ships as an installable dependency, and
`mission.py` delegates provenance persistence to
`bond_utilities.mission_io.record_provenance_outcome` with
`tests/test_mission.py` still asserting `seed == 1985` and a stable
`input_hash`. No rework of the pure core is required.

```bash
uv run pytest tests/test_mission.py -v
```

## Known limitations

Deliberately out of scope or accepted. These are **not** TODO items; they are
recorded so nobody re-litigates them.

- **ZORIN's acquisition is suboptimal, and the package says so rather than
  quietly switching sets.** The film-faithful scenario buys
  `amd_fab, nec_fab` (HHI 1528.9, fab share 0.680); the optimizer's answer on
  the same budget is `intel_fab, nec_fab` (HHI 1741.4, share 0.820) — a
  shortfall of 212.5 HHI points. This was audit finding 5 and is carried in
  `output/verify/a_view_to_a_kill.unresolved.json` (entry 2) as reported, not
  closed. `docs/manuscript/03_results.md` §"Scenario versus optimizer" and
  `docs/manuscript/00_abstract.md` both state it. **Honest scope:** every
  scenario-conditioned number in the manuscript (HHI, fab share, cascade,
  valley split) is conditioned on `experiment.scenario_acquired_firms` in
  `docs/manuscript/config.yaml`, *not* on the optimizer's answer. The package makes
  no claim that ZORIN's scheme is optimal. Do not "fix" this by pointing the
  scenario at the optimizer's set — that would delete the finding, not resolve
  it.

- **The cover-finance correction is disclosed, not reversible.** Correcting
  `cover_bankroll` (commit `0867663`) changed the published figures; the
  manuscript now carries the corrected values as tokens
  (`output/verify/a_view_to_a_kill.unresolved.json`, entry 1). Any artifact
  exported *before* that commit quotes numbers this package no longer produces.
  In-tree staleness was checked this session and is clean; the standing risk is
  tracked as D1.

- **The fleet coverage floor remains 90%.** See the
  [generated counts](docs/_generated/COUNTS.md) for the measured result.

- **`acquisition.py` has no price or valuation model.** The budget is a *count*
  of acquisitions by design. A monetary model is a different paper.

- **The datasets are model parameters, not measured field data.** The supply
  graph, mine geometry, valley fabs, and race card are documented, fixed,
  deterministic reconstructions — stated in `data/claim_ledger.yaml` and
  `docs/manuscript/05_experimental_setup.md`. Their job is to make the mathematics
  reproducible and testable, not to describe the 1985 semiconductor market.

- **The resolved manuscript *is* byte-identical across reruns** (fixed
  2026-08-05; this entry previously recorded the opposite). `GENERATION_TIMESTAMP`
  was a `datetime.now(timezone.utc)` reading rendered into
  `output/manuscript/05_experimental_setup.md` and
  `output/data/manuscript_variables.json`, so those two files changed on every
  regeneration while `AGENTS.md`, `docs/manuscript/02_methodology.md`, and
  `docs/manuscript/06_reproducibility.md` all claimed byte-identical reruns. Scoping
  the guardrail around the token, as this entry used to, was a narrowed claim
  rather than a fix. The token is now `MANUSCRIPT_DATE`, read from `paper.date`
  in `docs/manuscript/config.yaml`; the `now=` injection point is gone; and
  `tests/test_regeneration_determinism.py` runs the real generator twice in two
  processes, with real elapsed time between them, and diffs every persisted
  byte. The old `now=`-injection determinism test was the reason the breach
  survived — it pinned the varying input, so it could not fail.

- **`bond-utilities` is not a dependency, and `bond-orchestrator` needs no
  wiring.** `mission.py` is the only `bond_api` importer and the package
  resolves it lazily (PEP 562), so the pure core, figures, and manuscript
  pipeline all run when `bond-api` is absent —
  `tests/test_bond_api_fallback.py` pins this with a real import blocker plus
  positive and negative controls. The orchestrator discovers this film by slug
  `a_view_to_a_kill` via `bond_api.discovery`; `MissionProvider` is at module
  top level. Nothing further is required. (Adoption of the shared provenance
  helper is E3.)

## Verification

All of these must pass before a commit. Run from the package root, wherever the checkout
lives: `cd "$(git rev-parse --show-toplevel)"`.

| Command | Required result |
|---|---|
| `uv run pytest tests/ --cov=src --cov-fail-under=90` | All tests pass and the coverage gate holds |
| `uv run ruff check src/ scripts/ tests/` | No lint findings |
| `uv run ruff format --check src/ scripts/ tests/` | No formatting changes required |
| `uv run mypy src/ scripts/` | No type errors |
| `uv run python scripts/z_generate_manuscript_variables.py` | All tokens resolve and figures render |
| `git status --short` | Empty after a path-scoped commit |

Targeted suites:

```bash
uv run pytest tests/test_mission.py -v              # the FROZEN MissionProvider surface
uv run pytest tests/test_bond_api_fallback.py -v    # the no-bond_api fallback, with a real import blocker
uv run pytest tests/test_metrics_scenario.py -v     # every config knob must move a computed metric
uv run pytest tests/test_claim_ledger.py -v         # the ledger names generators and tokens, never numerals
uv run pytest tests/ --collect-only -q | tail -1    # test count alone
```

If `uv` fails with `Failed to initialize cache at $HOME/.cache/uv`, the
call is sandboxed — re-run it with the sandbox disabled. If `pyproject.toml`
changes, sync with `uv sync --all-extras`; a bare `uv sync` prunes pytest and
`uv run pytest` then silently resolves a different interpreter.

## Round-2 (2026-08-06)

This round closed C1–C4, V1 and V2 with regression coverage. The
monotonicity proof and equality tests below closed V3.

### Findings and fixes (each with a regression / negative-control test)

- **F1 (C2/C3/C4) — `race_market.market_odds` hardened.** The function silently
  renormalized non-probability input (`{"a": 80.0, "b": 20.0}` was accepted),
  carried an unreachable `else 0.0` conditional, and could emit decimal odds
  below 1.0 for any `p_i * overround > 1`. It now (a) rejects input whose
  values do not sum to 1 within `PROB_SUM_TOLERANCE`, (b) has no dead
  conditional, and (c) raises `ValueError` when any overround-scaled implied
  exceeds 1. Tests: `test_market_odds_rejects_un_normalized_input`,
  `test_market_odds_rejects_decimal_odds_below_one` (`test_race_market.py`).
- **F2 (V2) — the zero-probability odds branch is now exercised.** A genuinely
  zero-probability horse prices at `float("inf")`; pinned by
  `test_market_odds_zero_probability_prices_infinite_odds`.
- **F3 (new) — `kelly_fraction(p, inf)` returned NaN.** With infinite odds
  (market-implied probability 0) and a positive true chance,
  `edge / (odds - 1)` evaluated to `inf / inf = NaN`. Fixed to return the honest
  limit `p` as `odds -> inf`; test
  `test_kelly_fraction_on_infinite_odds_is_the_true_probability`.
- **F4 (new) — cross-module contract drift in `post_elimination_hhi`.**
  `monopoly_share` rejected unknown acquired firms while `post_elimination_hhi`
  silently ignored them, so a typo'd firm quietly changed the reported HHI.
  Added the same `ValueError`. Test
  `test_post_elimination_hhi_rejects_unknown_acquired_firm`
  (`test_validation_paths.py`).
- **F5 (C1) — the six unreachable defensive guards are closed** with
  `# pragma: no cover` plus a one-line invariant rationale
  in `chip_supply_chain.py`, `mine_flood.py` and `valley_impact.py`.
- **F6 (V1) — `zorin_fab` survivorship is bound to the shipped scenario.**
  Added `test_zorin_fab_is_a_computed_survivor_under_the_shipped_scenario`,
  which recomputes the survivor set from the config scenario (survivorship is
  scenario-dependent and `zorin_fab` is outside the acquisition-literal guard).
- **F7 (V3) — greedy is provably optimal; no discriminating fixture exists.**
  Exhaustive search found **zero** `regret > 0` cases (93,184 HHI scenarios +
  43,200 fab_share scenarios). Proof: for `post_elimination_hhi` the marginal
  gain of adding any fabricator is `c_x * (Z + sum_incumbent)` — its capacity
  times a factor common to all candidates — so greedy (largest each step) is
  exact on *every* market; `fab_share` is monotone in the acquired sum. The
  TODO's premise of a trap fixture was therefore wrong. Replaced the reliance
  on `test_greedy_never_beats_optimal`'s tie arm with
  `test_greedy_is_exact_for_the_monotone_acquisition_objectives`, asserting
  exact equality over a deterministic grid for both objectives.

### Manuscript improvements

- Corrected the greedy-regret narrative in `03_results.md`,
  `02_methodology.md`, and `07_scope_and_related_work.md` from "on this graph
  it happens to be zero" to the proven monotonicity statement.
- Added an explicit **`### Uncertainty`** subsection to
  `07_scope_and_related_work.md`: deterministic point estimates only, every
  result conditional on the scenario + datasets, sensitivity exercised by
  re-running under an alternative `experiment:` block.
