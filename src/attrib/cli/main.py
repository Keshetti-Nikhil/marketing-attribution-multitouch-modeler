"""Typer CLI: ``attrib info`` and ``attrib bench``."""

from __future__ import annotations

from pathlib import Path
from typing import Any, cast

import typer
from rich.console import Console
from rich.table import Table

from attrib.runner import run
from attrib.types import CHANNELS, DataSpec

app = typer.Typer(add_completion=False, help="Multi-touch attribution modeler.")
console = Console()


@app.command()
def info() -> None:
    spec = DataSpec()
    console.print(f"[bold]Journeys:[/bold] {spec.n_journeys:,}  channels: {len(CHANNELS)}")


@app.command()
def bench(
    out_dir: Path = typer.Option(Path("runs/latest")),
    n_journeys: int = typer.Option(350_000),
    seed: int = typer.Option(41902),
) -> None:
    spec = DataSpec(n_journeys=n_journeys, seed=seed)
    summary = run(out_dir, spec)
    console.print(
        f"journeys = {summary['n_journeys']:,}  touchpoints = {summary['n_touchpoints']:,}  "
        f"conversion rate = {summary['conversion_rate']:.3f}"
    )
    t = Table(title="Attribution error (distance from TRUE causal credit, lower better)")
    for c in ("model", "error", *CHANNELS):
        t.add_column(c)
    truth = cast("dict[str, float]", summary["true_credit"])
    t.add_row("TRUE", "0.000", *[f"{truth[c]:.2f}" for c in CHANNELS])
    for r in cast("list[dict[str, Any]]", summary["results"]):
        t.add_row(r["model"], f"{r['error']:.3f}", *[f"{r['credit'][c]:.2f}" for c in CHANNELS])
    console.print(t)


if __name__ == "__main__":
    app()
