"""Attribution scoring: distance from the true causal credit, and channel ROI."""

from __future__ import annotations

import numpy as np


def tv_distance(estimated: np.ndarray, truth: np.ndarray) -> float:
    """Total-variation distance between two credit distributions (0 = identical)."""
    return float(0.5 * np.abs(estimated - truth).sum())


def roi(credit: np.ndarray, spend: np.ndarray) -> np.ndarray:
    """Return on ad spend per channel = credit share / spend share."""
    spend_share = spend / spend.sum()
    out: np.ndarray = np.divide(
        credit, spend_share, out=np.zeros_like(credit), where=spend_share > 0
    )
    return out
