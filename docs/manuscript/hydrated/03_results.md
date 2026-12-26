# Results {#sec:results}

All figures and numeric results below are generated from the pure core by
`scripts/z_generate_manuscript_variables.py`; no number is hand-authored.

## Supply-chain monopoly

![Choke-point betweenness by firm](../../../output/figures/choke_points.png){#fig:choke_points}

Table: Supply-chain concentration under the ZORIN attack.

| Metric | Value |
|---|---|
| Firms / supply links | 12 / 18 |
| Market-wide HHI (pre-attack) | 892.2 |
| Market-wide HHI (post-acquisition, 2 fabs acquired: `amd_fab, nec_fab`) | 1528.9 |
| ZORIN fabrication capacity share | 0.680 |
| Top choke point (betweenness) | amkor |
| Starved fraction when the acquired fabs are dismantled (`amd_fab, nec_fab`) | 0.000 |

Acquiring `amd_fab, nec_fab` lifts market concentration from
HHI 892.2 to 1528.9 and hands ZORIN
0.680 of fabrication capacity — a decisive corner on the
market. The cascade model removes exactly the acquired-and-dismantled firms
(`amd_fab, nec_fab`); the fabricators left standing
(`intel_fab, zorin_fab`) still carry wafer supply through to every
assembly house, so nothing downstream is starved (starved fraction
0.000, starved firms: none). That is
the monopolist's intent: the acquired firms are removed from the supply
graph while the market ZORIN owns keeps flowing ([@fig:choke_points]).

## Flood-the-mine water ingress

![Flooded fraction of Main Strike over time](../../../output/figures/flood_curve.png){#fig:flood_curve}

At $10.0$ m$^3$/s into the `adit`, the Main Strike
network (8 chambers, 10 tunnels,
9100 m$^3$) floods $0.625$ of its chambers by
$900.0$ s; the lowest working (`vault`) flood time is
310.0 s ([@fig:flood_curve]). The critical single ingress
point is `adit`. The simulation conserves water mass to
$1.2e-15$ — machine precision.

## Race-form cover analytics

![Race-card form ratings by horse](../../../output/figures/race_cover.png){#fig:race_cover}

Over $20$ records ($5$ horses, $2.0$
halflife), the strongest form is `Silverado`
(form rating 0.808); Pegasus opens at win probability
0.213 ([@fig:race_cover]). A $0.2$
speed-index boost to Pegasus buys win probability `+0.035` while
carrying only $0.001$ detection risk, for a positive
expected value of $2924$ — a sustainable cover. Pushing
the boost toward the detection threshold collapses expected value as the
scheme is caught (see the methodology analysis in Section [@sec:methods]).

## Monopoly acquisition

![Optimal monopoly HHI by acquisition budget](../../../output/figures/acquisition_curve.png){#fig:acquisition_curve}

Table: Acquisition optimizer on the default market (budget 2).

| Metric | Value |
|---|---|
| Acquireable independent fabricators | amd_fab, intel_fab, nec_fab |
| Baseline HHI (buy nothing) | 1012.8 |
| Optimal acquired | intel_fab, nec_fab |
| Optimal HHI | 1741.4 |
| HHI gain vs baseline | 728.6 |
| Greedy baseline HHI | 1741.4 |
| Greedy regret | 0.0 |

The exhaustive optimum ([@fig:acquisition_curve]) lifts concentration from
1012.8 to 1741.4 with just 2
acquisitions. Greedy is exact here (regret 0.0) — and this is
*not* a happy accident of this dataset. Both acquisition objectives are
*strategically monotone*: the marginal gain of adding any fabricator is that
fabricator's capacity times a factor common to every candidate, so greedy is
provably optimal on *every* market, not merely this one (a proof sketch and an
exhaustive deterministic counterexample probe live in `test_acquisition.py`).
The exhaustive optimizer's remaining value is as a correctness oracle and as
the upper bound against which the scenario's shortfall is scored; the headline
remains the *scale* of the concentration a 2-firm buy achieves.

### Scenario versus optimizer

The scenario ZORIN actually executes and the answer this package's optimizer
returns are **not the same set**, and the difference is a result, not an
oversight. The film-faithful scenario buys `amd_fab, nec_fab`
(2 firms), scoring HHI 1528.9 and a
fabrication share of 0.680. On the same objective and the
same budget, the exhaustive optimum is `intel_fab, nec_fab` at
1741.4 and a share of 0.820. The scenario is
therefore strictly suboptimal by 212.5 HHI points.

We report this rather than reconcile it away. The package makes **no claim
that ZORIN's acquisition is optimal**; every scenario-conditioned number in
this manuscript (the HHI, share, cascade, and valley results above) is
conditioned on the acquisition set fixed in `manuscript/config.yaml`, not on
the optimizer's answer. The optimizer's role is to bound what the same market
would have permitted — and the bound says the scheme leaves
212.5 points of concentration on the table.

## Valley impact

![Silicon-valley fabricating capacity lost to the flood](../../../output/figures/valley_impact.png){#fig:valley_impact}

Table: Urban blast-reach of the flood at the decision horizon.

| Metric | Value |
|---|---|
| Valley fabs | 5 |
| Capacity loss (fraction inoperable) | 0.583 |
| Inoperable fabs | 3 |
| Victims | amd_fab, intel_fab, silicon_valley_fab |
| Survivors | nec_fab, zorin_fab |
| Survivors ZORIN acquires | nec_fab |
| Survivors ZORIN neither owns nor acquires | none |
| Victims ZORIN acquires | amd_fab |
| Victims ZORIN neither owns nor acquires | intel_fab, silicon_valley_fab |

By the horizon the flood's groundwater reach has disabled 3
of 5 valley fabrication plants — 0.583 of total
fabricating capacity ([@fig:valley_impact]) — leaving
2 operable: `nec_fab, zorin_fab`. ZORIN's own
`zorin_fab` is among them, sitting over the low-coupling `shaft_a` and
protected from the very flood he releases.

The victim list (`amd_fab, intel_fab, silicon_valley_fab`) is the more interesting result, because
coupling geometry alone decides who drowns. The split by ownership is one-sided.
On the losing side the flood is *not* discriminating: `amd_fab`
is destroyed even though ZORIN buys it, alongside the plants he never
acquires (`intel_fab, silicon_valley_fab`). On the surviving side it is
entirely discriminating: the survivors are ZORIN's own plant plus
`nec_fab`, which he acquires, and the number of
surviving plants he neither owns nor acquires is
0
(`none`). So the model contradicts the scheme's own
premise in exactly one direction: the flood spares no rival, but it does
destroy an asset ZORIN pays for — the acquisition plan and the sabotage plan
are not automatically consistent with each other.

Both directions of that claim are computed set operations
(`valley_metrics`), and `tests/test_manuscript_variables.py::test_valley_ownership_split_matches_the_manuscript_claim`
fails if either one stops holding, so this paragraph cannot outlive the data
it describes.

## Cover finance

The betting-market model prices the cover against an honest 1.12
overround book. Table: cover-bankroll plan for `Pegasus`.

| Metric | Value |
|---|---|
| Bankroll | 100000.0 |
| Boosted true win probability | 0.248 |
| Market-implied probability | 0.238 |
| Value edge per unit | 0.0415 |
| Kelly fraction | 0.0130 |
| Kelly stake (USD) | 1298 |
| Expected profit (USD) | 54 |

The manipulated horse's true probability (0.248) exceeds the
market-implied (0.238) by an edge of 0.0415 per unit
staked, which justifies a Kelly stake of 1298 against the
100000.0 bankroll. Both probabilities come from the *same*
softmax over form ratings — the honest book prices the un-boosted ratings and
the true chance prices the boosted ones — so the edge measures the boost and
nothing else. That a single horse's true chance exceeds the honest market's
price is exactly the statistical anomaly the cover-risk model would flag: the
cover is profitable only while it stays undetectable.
