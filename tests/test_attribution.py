"""Tests for the attribution models and the headline ordering."""

from __future__ import annotations

import pytest

from attrib.bench import metrics as M
from attrib.data.generate import generate
from attrib.models.attribution import MODELS
from attrib.types import CHANNELS, DataSpec


@pytest.fixture(scope="module")
def journeys():  # type: ignore[no-untyped-def]
    return generate(DataSpec(n_journeys=40000, seed=3))


def test_every_model_returns_a_distribution(journeys) -> None:  # type: ignore[no-untyped-def]
    for fn in MODELS.values():
        c = fn(journeys)
        assert c.shape == (len(CHANNELS),)
        assert abs(c.sum() - 1.0) < 1e-6
        assert (c >= 0).all()


def test_last_touch_overcredits_lower_funnel(journeys) -> None:  # type: ignore[no-untyped-def]
    lt = dict(zip(CHANNELS, MODELS["last_touch"](journeys), strict=True))
    truth = dict(zip(CHANNELS, journeys.true_credit, strict=True))
    assert lt["branded_search"] > truth["branded_search"] * 3  # massively over-credited
    assert lt["display"] < truth["display"] * 0.5  # starved


def test_logistic_lift_recovers_the_truth(journeys) -> None:  # type: ignore[no-untyped-def]
    err = M.tv_distance(MODELS["logistic_lift"](journeys), journeys.true_credit)
    assert err < 0.10


def test_logistic_beats_last_touch_and_markov(journeys) -> None:  # type: ignore[no-untyped-def]
    log_err = M.tv_distance(MODELS["logistic_lift"](journeys), journeys.true_credit)
    lt_err = M.tv_distance(MODELS["last_touch"](journeys), journeys.true_credit)
    mk_err = M.tv_distance(MODELS["markov_removal"](journeys), journeys.true_credit)
    assert log_err < mk_err
    assert mk_err < lt_err  # the path-based data-driven model still beats last-touch...
    assert log_err < lt_err / 3  # ...but only the lift model recovers the truth


def test_last_touch_is_the_worst_model(journeys) -> None:
    errs = {n: M.tv_distance(fn(journeys), journeys.true_credit) for n, fn in MODELS.items()}
    assert max(errs, key=lambda k: errs[k]) == "last_touch"
