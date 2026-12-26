# Abstract

**A View to a Kill (1985) · mission codename ZORIN**

This package implements **A View to a Kill: ZORIN — Special-Agent Mission Software** as a deterministic,
fully-tested special-agent mission model. It operationalizes the film's
central scheme through six pure, infrastructure-free domain modules:

1. **Microchip supply-chain security graph**
   (`chip_supply_chain.py`) — a directed graph of the mid-1980s semiconductor
   market ($12$ firms, $18$ supply links across four
   stages). Concentration (HHI), Brandes betweenness choke points,
   single-source dependence, and cascade failure quantify the monopoly
   attack.
2. **Monopoly acquisition optimizer** (`acquisition.py`) — the budgeted
   selection problem of which independent fabricators ZORIN buys to corner
   the market. Exhaustive search for the optimal acquisition
   (`intel_fab, nec_fab`) raises market-wide HHI from a
   1012.8 baseline to 1741.4 with a budget of
   2, a gain of 728.6. The set the film-faithful
   scenario buys (`amd_fab, nec_fab`) is a different set scoring
   1528.9; the scheme is suboptimal by
   212.5 HHI points, and we report that rather than
   claim optimality for it.
3. **Flood-the-mine water-ingress dynamics** (`mine_flood.py`) — a
   mass-conserving deterministic Euler simulation of water flowing through
   the 8-chamber "Main Strike" network, flooding
   0.625 of it by 900.0 s with a
   water-balance error of $1.2e-15$ (machine precision).
4. **Valley impact / urban sabotage** (`valley_impact.py`) — couples the
   flood to the fabs above: rising groundwater disables
   3 of 5 valley fabs, 0.583 of
   fabricating capacity. ZORIN's own plant is among the
   2 survivors (`nec_fab, zorin_fab`); the other
   survivor is `nec_fab`, which he acquires, so the
   number of surviving plants he neither owns nor acquires is
   0. The bluntness runs the other way:
   `amd_fab`, a plant ZORIN buys, is destroyed by his own
   flood.
5. **Horse-race form analytics** (`race_analytics.py`) — normalized speed
   indices, EWMA ratings, softmax win probabilities, and a
   signal-detection cover-risk model. A subtle 0.2
   speed-index boost to Pegasus carries only 0.001
   detection risk (expected value 2924); a blatant boost
   is caught.
6. **Racing betting-market / cover-finance** (`race_market.py`) — converts
   the softmax win probabilities to honest-market decimal odds under a
   1.12 overround, and prices the cover: Pegasus's
   boosted true probability (0.248) exceeds the market-implied
   (0.238), yielding a positive value edge (0.0415) and
   a Kelly stake of 1298 — the exact anomaly to detect.

Every metric is computed, not asserted: figures, manuscript tokens, and the
BOND-API mission provider all draw from the same pure core (seed 1985, fully
deterministic). Keywords: microchip supply-chain security, monopoly choke points, herfindahl-hirschman index, betweenness centrality, budgeted acquisition optimization, water-ingress dynamics, mine flooding simulation, groundwater inundation damage, horse-race form analytics, cover-operation modeling, signal-detection theory, kelly criterion, betting-market pricing, reproducible research, deterministic simulation.
