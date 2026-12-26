# Experimental Setup

All experiments are deterministic and fully prescribed by
`manuscript/config.yaml`, whose `experiment:` block is loaded by
`src/a_view_to_a_kill/manuscript_variables.py`, converted to a
`metrics.MissionScenario`, and threaded into the models that produce every
computed token below. Editing a knob here changes the results, not only the
echo of the file — `tests/test_metrics_scenario.py` fails if any knob is
inert.

## Fixed model data

The datasets are hard-coded, documented model parameters in the pure core and
annotated in `data/claim_ledger.yaml`:

- **Supply chain** (`chip_supply_chain.py`): 12 firms across the
  stages `wafer, fabrication, assembly, distribution` with 18
  forward-flowing supply links; per-firm capacities fixed in the module. The
  acquisition optimizer (`acquisition.py`) derives its candidate set from this
  same graph — the amd_fab, intel_fab, nec_fab non-ZORIN fabricators — so it adds no
  dataset of its own.
- **Mine network** (`mine_flood.py`): 8 chambers with
  volume/area/elevation, 10 tunnels with cross-sectional area;
  total capacity 9100 m$^3$.
- **Valley fabs** (`valley_impact.py`): 5 surface fabrication
  plants, each with a capacity, a coupled mine chamber, a foundation elevation
  (m above datum), and a hydraulic leakage coefficient in $[0, 1]$.
- **Race card** (`race_analytics.py`): 20 form records
  (5 horses x 4 races) with distance,
  going, weight, and time.
  The betting market (`race_market.py`) is derived from the resulting win
  probabilities under the configured overround — again, no separate dataset.

## Simulation parameters

Scenario knobs come from `manuscript/config.yaml`; structural model constants
(discharge coefficient, Euler timestep, detection threshold, par pace, base
weight, purse, penalty, seed) are defined in the pure modules. Both are
surfaced here as computed tokens, so neither can drift from the code.

- Flood ingress rate: 10.0 m$^3$/s, horizon
  900.0 s, Euler timestep 1.0 s, discharge
  coefficient 0.60.
- Race-form EWMA halflife: 2.0 races.
- Cover boost to Pegasus: 0.2 speed-index units; natural
  race-to-race variability 0.5; detection threshold
  1.0.
- Acquisition budget: 2 independent fabricators.
- Scenario acquisition set (what ZORIN actually buys, distinct from the
  optimizer's answer): `amd_fab, nec_fab`.
- Cover betting bankroll: 100000.0 USD; bookmaker overround
  1.12.
- Mission RNG seed: 1985 (fixed; no randomness is ever drawn).

## Software environment

- Python 3.14.10
- numpy, matplotlib, PyYAML; BOND-API protocol via path dependency
- Manuscript source date 2026-08-04, declared in
  `manuscript/config.yaml`. The generator reads no wall clock, so this line —
  like every other line — is the same on every rerun.
