"""Orchestration: generate journeys, run every attribution model, score, chart."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import numpy as np

from attrib.bench import metrics as M
from attrib.data.generate import SPEND, generate
from attrib.models.attribution import MODELS
from attrib.types import CHANNELS, DataSpec, Model, ModelResult


def run(out_dir: Path, spec: DataSpec) -> dict[str, Any]:
    out_dir.mkdir(parents=True, exist_ok=True)
    journeys = generate(spec)
    truth = journeys.true_credit

    results: list[ModelResult] = []
    roi_by_model: dict[str, list[float]] = {}
    for name, fn in MODELS.items():
        credit = fn(journeys)
        results.append(
            ModelResult(
                model=Model(name),
                credit={c: float(v) for c, v in zip(CHANNELS, credit, strict=True)},
                error=M.tv_distance(credit, truth),
            )
        )
        roi_by_model[name] = M.roi(credit, SPEND).tolist()

    summary: dict[str, Any] = {
        "spec": spec.model_dump(),
        "n_journeys": spec.n_journeys,
        "n_touchpoints": journeys.n_touchpoints,
        "conversion_rate": float(journeys.converted.mean()),
        "channels": CHANNELS,
        "true_credit": {c: float(v) for c, v in zip(CHANNELS, truth, strict=True)},
        "spend_share": (SPEND / SPEND.sum()).tolist(),
        "results": [r.model_dump() for r in results],
        "roi_by_model": roi_by_model,
    }
    (out_dir / "summary.json").write_text(json.dumps(summary, indent=2, default=str))

    from attrib.viz.charts import render_all

    render_all(results, truth, roi_by_model, np.asarray(SPEND), Path("results/figures"))
    return summary
