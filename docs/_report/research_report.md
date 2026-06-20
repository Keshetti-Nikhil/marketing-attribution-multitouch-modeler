---
title: "Credit the Cause, Not the Closer: A 908k-Touchpoint Attribution Bench"
subtitle: "Why last-touch is catastrophically wrong and even Markov attribution misses incrementality"
author: "Nikhil Keshetti"
date: "2025-07-16"
---

# 1. The premise

Every marketing team divides conversion credit among channels, and the model they pick
silently decides which campaigns look like heroes and which look like waste. The trouble is
that the data alone cannot tell you the right answer: you observe which channels a converting
user touched, but not what would have happened without each one. This benchmark sidesteps that
by generating the journeys from a known causal model, so each channel's true incremental
contribution is computable analytically, and every attribution model can be scored against the
real answer rather than against fashion. The conclusion is uncomfortable for the industry
default: last-touch is the worst model tested, and the "data-driven" Markov removal effect that
is sold as the fix only partly helps.

# 2. The causal ground truth

Six channels span the funnel, each with a true causal lift (its log-odds contribution to
conversion) and a position tendency. Upper-funnel channels — display, social — carry large lift
and appear early; lower-funnel channels — retargeting, branded search — carry small lift and
appear late, frequently as the last touch. A user's conversion probability is the logistic of a
baseline plus the lifts of the channels they were exposed to. Because that model is known, the
true incremental contribution of channel *c* is `Σ_journeys (p(convert) − p(convert without
c))`, summed over every journey containing *c*: the expected conversions that would not have
happened without it. Normalised across channels, that is the credit distribution every model is
trying to recover. It is dominated by display (0.30) and social (0.24); branded search and
retargeting together are worth 0.13.

# 3. Seven models, one yardstick

Five are heuristics that distribute each converting journey's credit by a fixed rule:
last-touch (all to the final channel), first-touch (all to the first), linear (even), time-decay
(weighted toward the end), and position-based (40/40/20). The sixth is the data-driven Markov
removal effect: build a transition chain over channels with conversion and null absorbing
states, and credit each channel by the relative drop in conversion probability when its
incoming transitions are rerouted to null. The seventh is a logistic lift model: regress
conversion on channel presence and credit each channel by its estimated coefficient times its
exposure. Each model's error is the total-variation distance from the true credit.

# 4. Results

| Model | Error | display | social | retargeting | branded |
|---|---|---|---|---|---|
| TRUE | 0.000 | 0.30 | 0.24 | 0.07 | 0.06 |
| last_touch | 0.625 | 0.03 | 0.04 | 0.30 | 0.45 |
| time_decay | 0.323 | 0.13 | 0.13 | 0.21 | 0.24 |
| first_touch | 0.254 | 0.49 | 0.31 | 0.02 | 0.02 |
| markov_removal | 0.249 | 0.16 | 0.15 | 0.18 | 0.20 |
| position_based | 0.236 | 0.23 | 0.17 | 0.16 | 0.21 |
| linear | 0.196 | 0.19 | 0.17 | 0.16 | 0.17 |
| logistic_lift | 0.060 | 0.34 | 0.26 | 0.05 | 0.02 |

![Attribution error](../../results/figures/chart_1.png){width=49%}
![Credit: true vs last-touch vs Markov](../../results/figures/chart_2.png){width=49%}

![Last-touch over/under-credit](../../results/figures/chart_3.png){width=49%}
![Credit heatmap](../../results/figures/chart_5.png){width=49%}

# 5. Last-touch credits the closer

Last-touch is wrong by 0.625 — by far the largest error — and the table shows exactly how. It
gives branded search 45% of all credit against a true value of 6%, a 7.5× over-credit, and
display 3% against a true 30%, a 10× under-credit. The mechanism is not subtle: branded search
and retargeting are the *last* thing a converting user does, because by then they have already
decided to buy and are typing the brand name or clicking the retargeting ad on their way to
checkout. Crediting the last touch credits the moment of purchase, not the marketing that caused
it. A team optimising on last-touch will defund display and social — the channels that actually
generated the demand — and pour budget into the cheap closers, which is precisely the death
spiral the model produces.

# 6. The Markov removal effect is path-based, not causal

The interesting near-miss is the Markov model, marketed as the rigorous, data-driven antidote to
last-touch. It is better — 0.249 versus 0.625 — but it does not recover the truth, and it fails
in the same direction: it still hands branded search (0.20) more than display (0.16), inverting
their true order. The reason is structural. The removal effect asks "how many converting paths
break if this channel disappears," and channels that sit just before the conversion absorbing
state are on a huge number of paths, so removing them looks devastating. That measures
*positional necessity*, not *incremental causation*. A channel can be on every winning path
without causing any of the wins. The Markov chain is a more sophisticated way of counting paths,
and counting paths is the original sin.

# 7. Modeling the conversion recovers incrementality

The logistic lift model is the only one that recovers the truth, at error 0.060 — an order of
magnitude better than last-touch. Instead of distributing credit along the path, it estimates a
model of conversion as a function of which channels were present, and credits each channel by
its fitted lift times how often it was shown. Because the generative touchpoints are assigned
independently of one another, that regression identifies the true causal coefficients, and the
credit it produces tracks the true distribution channel by channel. The lesson generalises
beyond the simulation: attribution is a causal-inference problem, and the way to answer a causal
question is to model the outcome and estimate effects, not to apportion a converting path.

![Channel ROI flips](../../results/figures/chart_4.png){width=49%}
![Spend vs true value](../../results/figures/chart_6.png){width=49%}

# 8. Threats to validity

The clean win for the lift model depends on touchpoints being assigned independently; in real
data, exposure is confounded (users who see retargeting are already interested), and the naive
regression would absorb that selection as lift. The honest reading is therefore comparative,
not absolute: path-credit models — including Markov — systematically over-credit terminal
channels, and only a model of the conversion outcome can recover incrementality, but doing so
correctly on observational data requires controlling the confounding that this simulation omits.
The gold standard remains geo or holdout experiments; the lift model is the best one can do from
logs, and it still beats every path-credit heuristic by a wide margin.

# 9. Takeaways

1. **Do not use last-touch.** It over-credited branded search 7.5× and under-credited display
   10×, the worst model in the test and the industry default.
2. **"Data-driven" is not the same as causal.** The Markov removal effect is path-based and
   still over-credits the closers.
3. **Model the conversion, don't apportion the path.** The logistic lift model recovered the
   true credit an order of magnitude better.
4. **Attribution drives budget.** Channel ROI rankings flip between models, so the wrong model
   defunds the channels that actually create demand.
