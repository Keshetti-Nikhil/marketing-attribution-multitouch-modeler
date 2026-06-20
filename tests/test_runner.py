"""End-to-end smoke test for the runner."""

from __future__ import annotations

import json
from pathlib import Path

from attrib.runner import run
from attrib.types import DataSpec


def test_run_writes_summary_and_figures(tmp_path: Path, monkeypatch) -> None:  # type: ignore[no-untyped-def]
    monkeypatch.chdir(tmp_path)
    out = tmp_path / "runs" / "latest"
    run(out, DataSpec(n_journeys=30000))
    assert (out / "summary.json").exists()
    data = json.loads((out / "summary.json").read_text())
    assert len(data["results"]) == 7
    figs = list((tmp_path / "results" / "figures").glob("chart_*.png"))
    assert len(figs) == 6


def test_logistic_is_best_and_last_touch_worst(tmp_path: Path, monkeypatch) -> None:  # type: ignore[no-untyped-def]
    monkeypatch.chdir(tmp_path)
    summary = run(tmp_path / "r", DataSpec(n_journeys=40000))
    errs = {r["model"]: r["error"] for r in summary["results"]}
    assert min(errs, key=lambda k: errs[k]) == "logistic_lift"
    assert max(errs, key=lambda k: errs[k]) == "last_touch"
