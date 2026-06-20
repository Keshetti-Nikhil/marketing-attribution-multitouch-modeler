"""Tests for the journey generator and its causal ground truth."""

from __future__ import annotations

import numpy as np

from attrib.data.generate import generate
from attrib.types import CHANNELS, DataSpec


def test_shapes_and_touchpoints() -> None:
    j = generate(DataSpec(n_journeys=5000))
    assert len(j.sequences) == 5000
    assert j.converted.shape == (5000,)
    assert j.n_touchpoints == sum(len(s) for s in j.sequences)


def test_determinism() -> None:
    a = generate(DataSpec(n_journeys=3000, seed=7))
    b = generate(DataSpec(n_journeys=3000, seed=7))
    assert np.array_equal(a.converted, b.converted)
    assert np.allclose(a.true_credit, b.true_credit)


def test_true_credit_is_a_distribution() -> None:
    j = generate(DataSpec(n_journeys=4000))
    assert abs(j.true_credit.sum() - 1.0) < 1e-9
    assert (j.true_credit >= 0).all()


def test_upper_funnel_has_more_true_value() -> None:
    # display/social drive more incremental conversion than branded_search/retargeting.
    j = generate(DataSpec(n_journeys=20000))
    cred = dict(zip(CHANNELS, j.true_credit, strict=True))
    assert cred["display"] > cred["branded_search"]
    assert cred["social"] > cred["retargeting"]


def test_lower_funnel_is_often_the_last_touch() -> None:
    # branded_search/retargeting end journeys more than they start them.
    j = generate(DataSpec(n_journeys=20000))
    last = [s[-1] for s in j.sequences]
    bi = CHANNELS.index("branded_search")
    first = [s[0] for s in j.sequences]
    assert last.count(bi) > first.count(bi) * 3
