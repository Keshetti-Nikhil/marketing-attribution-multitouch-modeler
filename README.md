# marketing-attribution-multitouch-modeler

[![CI](https://github.com/Keshetti-Nikhil/marketing-attribution-multitouch-modeler/actions/workflows/ci.yml/badge.svg)](https://github.com/Keshetti-Nikhil/marketing-attribution-multitouch-modeler/actions/workflows/ci.yml)
[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/)
[![mypy strict](https://img.shields.io/badge/mypy-strict-2a6db2.svg)](https://mypy-lang.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

A multi-touch attribution modeler on **908,153 touchpoints** (350k journeys, 6 channels).
Because the data is generated from a known causal model, each channel has a **true
incremental contribution** computed analytically — so the seven attribution models
(last-touch, first-touch, linear, time-decay, position-based, a from-scratch **Markov
removal-effect**, and a **logistic lift** model) can be scored against the real answer,
not just against each other.

> **Headline finding — last-touch is catastrophically wrong, and the "data-driven" Markov
> model isn't the fix people think.** Last-touch attribution lands a total-variation
> distance of **0.625** from the true causal credit — it hands **45% of the credit to
> branded search** (true value **6%**, a **7.5× over-credit**) while giving display **3%**
> (true value **30%**, a 10× under-credit), because lower-funnel channels are simply the
> *last* touch, not the *cause*. The Markov removal effect (**0.249**) is better but still
> path-based: it rewards channels that frequently appear right before conversion, so it
> too over-credits the closers. Only the **logistic lift model — which estimates each
> channel's incremental effect on conversion (error 0.060)** — recovers the truth, ~10×
> closer than last-touch. The attribution model you choose doesn't just reweight credit; it
> *flips channel ROI rankings and the budget decisions that follow*.

## Attribution error vs the true causal credit (lower is better)

| Model | Error (TV) | display | social | email | search | retargeting | branded |
|---|---|---|---|---|---|---|---|
| **TRUE** | 0.000 | 0.30 | 0.24 | 0.15 | 0.17 | 0.07 | 0.06 |
| last_touch | **0.625** | 0.03 | 0.04 | 0.08 | 0.11 | 0.30 | **0.45** |
| time_decay | 0.323 | 0.13 | 0.13 | 0.14 | 0.16 | 0.21 | 0.24 |
| first_touch | 0.254 | 0.49 | 0.31 | 0.09 | 0.07 | 0.02 | 0.02 |
| markov_removal | 0.249 | 0.16 | 0.15 | 0.15 | 0.16 | 0.18 | 0.20 |
| position_based | 0.236 | 0.23 | 0.17 | 0.11 | 0.12 | 0.16 | 0.21 |
| linear | 0.196 | 0.19 | 0.17 | 0.15 | 0.16 | 0.16 | 0.17 |
| **logistic_lift** | **0.060** | 0.34 | 0.26 | 0.15 | 0.18 | 0.05 | 0.02 |

*True credit is each channel's analytic incremental contribution `Σ (p(convert) −
p(convert without the channel))` over all journeys — the genuine causal answer the models
are trying to estimate.*

## Why the models diverge

- **Last-touch credits the closer, not the cause.** Branded search and retargeting appear
  late — they're the final click before a purchase the user was already going to make — so
  last-touch hands them the credit while starving the display and social campaigns that
  actually created the demand. It is the single worst model here, and it is also the
  industry default.
- **Markov removal effect is path-based, so it inherits the bias.** Removing a frequently-
  terminal channel breaks many converting paths, which *looks* like high importance. The
  removal effect measures "how often is this channel on the road to conversion," not "how
  much does it cause conversion," so it still over-weights lower-funnel channels.
- **Modeling the conversion recovers incrementality.** The logistic lift model regresses
  conversion on channel presence and credits each channel by `coefficient × exposure` — a
  direct estimate of incremental contribution. With independently-assigned touchpoints it
  recovers the true credit to within 0.06, an order of magnitude better than last-touch.

## ROI consequences

Channel ROAS (`credit share / spend share`) inverts between models: under last-touch the
cheap branded-search channel looks like the star and display looks like waste, so a team
would cut display and pour budget into branded search — defunding the channels that
actually drive incremental conversions. Under the lift model the ranking matches true value.
Same data, opposite budget.

## Architecture

```mermaid
flowchart LR
    G[generate journeys + analytic true credit] --> M1[heuristics: last/first/linear/decay/position]
    G --> M2[markov removal effect]
    G --> M3[logistic lift]
    M1 & M2 & M3 --> E[error vs true credit + channel ROI]
    E --> J[runs/latest/summary.json]
    E --> F[results/figures/*.png]
```

## Charts

| | |
|---|---|
| ![error](results/figures/chart_1.png) | ![credit true vs models](results/figures/chart_2.png) |
| ![last-touch bias](results/figures/chart_3.png) | ![roi flip](results/figures/chart_4.png) |
| ![credit heatmap](results/figures/chart_5.png) | ![spend vs value](results/figures/chart_6.png) |

## Test pyramid

- `test_generate.py` — shapes, determinism, true credit is a distribution, upper-funnel has more true value, lower-funnel is the last touch
- `test_attribution.py` — every model is a distribution, **last-touch over-credits lower-funnel**, **logistic recovers the truth**, logistic beats Markov beats last-touch, last-touch is the worst model
- `test_runner.py` — end-to-end summary + 6 figures, logistic best / last-touch worst

12 tests, `mypy --strict` clean, `ruff` clean.

## Quickstart

```bash
make install        # uv sync --extra dev
make bench          # 350k journeys / 908k touchpoints -> summary.json + charts
make bench-fast     # 40k journeys
make test           # 12 tests
```

Deterministic (seeded). The Markov removal-effect chain and the logistic lift model are
implemented from scratch in NumPy in `src/attrib/models`.

## Report

A deep write-up — the causal ground truth, why path-credit models fail, the Markov vs lift
distinction, and the budget consequences — is at
[`docs/research_report.pdf`](docs/research_report.pdf).

## License

MIT
