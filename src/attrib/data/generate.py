"""Deterministic generator of marketing journeys with a known causal ground truth.

Each channel has a TRUE causal lift (its log-odds contribution to conversion) and a
position tendency (how late it tends to appear in a journey). Lower-funnel channels
(retargeting, branded_search) appear late -- often as the LAST touch -- but carry little
lift: they close users who would mostly have converted anyway. Because the generative
model is known, we can compute each channel's true incremental contribution analytically
and score every attribution model against it.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from attrib.types import CHANNELS, DataSpec

# (true causal lift, position tendency in [0,1], inclusion probability)
_PROPS = {
    "display": (0.90, 0.10, 0.42),
    "social": (0.75, 0.20, 0.40),
    "email": (0.50, 0.45, 0.38),
    "search_generic": (0.55, 0.52, 0.40),
    "retargeting": (0.20, 0.82, 0.46),
    "branded_search": (0.15, 0.92, 0.50),
}
LIFT = np.array([_PROPS[c][0] for c in CHANNELS])
_POS = np.array([_PROPS[c][1] for c in CHANNELS])
_INCL = np.array([_PROPS[c][2] for c in CHANNELS])
# per-channel media spend (relative units) used for ROI; upper-funnel costs more.
SPEND = np.array([3.0, 2.6, 0.8, 1.8, 1.2, 0.6])


def _sigmoid(z: float) -> float:
    return float(1.0 / (1.0 + np.exp(-z)))


@dataclass
class Journeys:
    sequences: list[list[int]]  # channel-index sequences per user
    converted: np.ndarray  # [n] bool sampled outcome
    true_credit: np.ndarray  # [n_channels] normalized true causal credit share
    n_touchpoints: int


def generate(spec: DataSpec) -> Journeys:
    rng = np.random.default_rng(spec.seed)
    n = spec.n_journeys
    k = len(CHANNELS)
    sequences: list[list[int]] = []
    converted = np.empty(n, dtype=bool)
    incremental = np.zeros(k)  # analytic incremental conversions per channel
    touchpoints = 0

    for i in range(n):
        present = rng.random(k) < _INCL
        if not present.any():
            present[rng.integers(0, k)] = True
        idx = np.flatnonzero(present)
        order = np.argsort(_POS[idx] + rng.normal(0, 0.12, idx.size))
        seq = idx[order].tolist()
        sequences.append(seq)
        touchpoints += len(seq)

        s = float(spec.base_logit + LIFT[seq].sum())
        p_full = _sigmoid(s)
        converted[i] = rng.random() < p_full
        for c in seq:
            p_minus = _sigmoid(s - LIFT[c])
            incremental[c] += p_full - p_minus

    true_credit = incremental / incremental.sum()
    return Journeys(
        sequences=sequences,
        converted=converted,
        true_credit=true_credit,
        n_touchpoints=touchpoints,
    )
