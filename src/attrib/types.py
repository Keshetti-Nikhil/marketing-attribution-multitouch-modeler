"""Typed specs and results for the multi-touch attribution modeler."""

from __future__ import annotations

from enum import StrEnum

from pydantic import BaseModel, Field

# Channels ordered roughly upper-funnel -> lower-funnel. Each has a TRUE causal lift and a
# position tendency (how late in the journey it tends to appear). Lower-funnel channels
# (retargeting, branded_search) tend to be the LAST touch but drive little incremental
# conversion -- they close users who would mostly convert anyway.
CHANNELS = ["display", "social", "email", "search_generic", "retargeting", "branded_search"]


class Model(StrEnum):
    LAST_TOUCH = "last_touch"
    FIRST_TOUCH = "first_touch"
    LINEAR = "linear"
    TIME_DECAY = "time_decay"
    POSITION = "position_based"
    MARKOV = "markov_removal"  # data-driven removal effect (still path-based)
    LOGISTIC = "logistic_lift"  # models conversion ~ channel presence; recovers incrementality


class DataSpec(BaseModel):
    n_journeys: int = Field(default=350_000, ge=100)
    base_logit: float = Field(default=-2.6)  # baseline conversion propensity
    seed: int = Field(default=41902)


class ModelResult(BaseModel):
    model: Model
    credit: dict[str, float]  # estimated credit share per channel (sums to 1)
    error: float  # total-variation distance from the true causal credit (lower = better)
