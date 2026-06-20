"""Attribution models: five heuristics and a data-driven Markov removal-effect model.

Each returns a credit share per channel (summing to 1). Heuristics distribute the credit
for each converting journey by a fixed rule; the Markov model builds a transition chain
over channels and measures each channel's removal effect on the conversion probability.
"""

from __future__ import annotations

import numpy as np

from attrib.data.generate import Journeys
from attrib.types import CHANNELS

K = len(CHANNELS)


def _normalize(credit: np.ndarray) -> np.ndarray:
    total = credit.sum()
    return credit / total if total > 0 else credit


def _heuristic(journeys: Journeys, weights_fn) -> np.ndarray:  # type: ignore[no-untyped-def]
    credit = np.zeros(K)
    for seq, conv in zip(journeys.sequences, journeys.converted, strict=True):
        if not conv:
            continue
        w = weights_fn(len(seq))
        for pos, c in enumerate(seq):
            credit[c] += w[pos]
    return _normalize(credit)


def last_touch(j: Journeys) -> np.ndarray:
    return _heuristic(j, lambda n: [0.0] * (n - 1) + [1.0])


def first_touch(j: Journeys) -> np.ndarray:
    return _heuristic(j, lambda n: [1.0] + [0.0] * (n - 1))


def linear(j: Journeys) -> np.ndarray:
    return _heuristic(j, lambda n: [1.0 / n] * n)


def time_decay(j: Journeys, half_life: float = 1.5) -> np.ndarray:
    def w(n: int) -> list[float]:
        raw = [0.5 ** ((n - 1 - p) / half_life) for p in range(n)]
        s = sum(raw)
        return [x / s for x in raw]

    return _heuristic(j, w)


def position_based(j: Journeys) -> np.ndarray:
    def w(n: int) -> list[float]:
        if n == 1:
            return [1.0]
        if n == 2:
            return [0.5, 0.5]
        mid = [0.2 / (n - 2)] * (n - 2)
        return [0.4, *mid, 0.4]

    return _heuristic(j, w)


def markov_removal(j: Journeys) -> np.ndarray:
    """Data-driven attribution via the removal effect on an absorbing Markov chain.

    States: start, the K channels, conversion, null. Each channel's credit is the relative
    drop in conversion probability when that channel is removed (its incoming transitions
    rerouted to null).
    """
    n_states = K + 3
    start, conv, null = 0, K + 1, K + 2  # channel c is state c+1
    counts = np.zeros((n_states, n_states))
    for seq, converted in zip(j.sequences, j.converted, strict=True):
        prev = start
        for c in seq:
            counts[prev, c + 1] += 1
            prev = c + 1
        counts[prev, conv if converted else null] += 1

    row = counts.sum(axis=1, keepdims=True)
    p = np.divide(counts, row, out=np.zeros_like(counts), where=row > 0)

    transient = [start] + [c + 1 for c in range(K)]
    absorbing = [conv, null]

    def conv_prob(pmat: np.ndarray) -> float:
        q = pmat[np.ix_(transient, transient)]
        r = pmat[np.ix_(transient, absorbing)]
        n = np.linalg.inv(np.eye(len(transient)) - q)
        b = n @ r
        return float(b[transient.index(start), 0])  # absorption into conv from start

    base = conv_prob(p)
    effects = np.zeros(K)
    for c in range(K):
        pm = p.copy()
        col = c + 1
        pm[:, null] += pm[:, col]  # reroute transitions into c -> null
        pm[:, col] = 0.0
        removed = conv_prob(pm)
        effects[c] = max(0.0, 1.0 - (removed / base if base > 0 else 0.0))
    return _normalize(effects)


def logistic_lift(j: Journeys, lr: float = 0.3, iters: int = 400) -> np.ndarray:
    """Model conversion as a function of channel PRESENCE and credit each channel by its
    estimated lift x exposure. Unlike the path-credit models, this estimates each
    channel's incremental contribution directly, so it recovers the causal ground truth
    when channels are assigned independently.
    """
    n = len(j.sequences)
    x = np.zeros((n, K))
    for i, seq in enumerate(j.sequences):
        x[i, seq] = 1.0
    y = j.converted.astype(float)
    xb = np.column_stack([np.ones(n), x])
    w = np.zeros(K + 1)
    for _ in range(iters):
        p = 1.0 / (1.0 + np.exp(-(xb @ w)))
        w += lr * xb.T @ (y - p) / n
    coef = np.clip(w[1:], 0.0, None)
    contribution = coef * x.mean(axis=0)  # lift x exposure ~ incremental conversions
    return _normalize(contribution)


MODELS = {
    "last_touch": last_touch,
    "first_touch": first_touch,
    "linear": linear,
    "time_decay": time_decay,
    "position_based": position_based,
    "markov_removal": markov_removal,
    "logistic_lift": logistic_lift,
}
