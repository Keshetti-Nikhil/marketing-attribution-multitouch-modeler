"""Six charts for the attribution arena. Palette 'Campaign Coral', unique to this repo."""

from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from attrib.types import CHANNELS, ModelResult

_COLORS = ["#2F4858", "#33658A", "#55846E", "#86BBD8", "#F6AE2D", "#F26419"]
_BG, _GRID, _ACCENT, _OK = "#F4F5F2", "#DCDFD8", "#F26419", "#55846E"


def _style() -> None:
    matplotlib.rcParams.update(
        {
            "figure.facecolor": _BG,
            "axes.facecolor": _BG,
            "savefig.facecolor": _BG,
            "axes.edgecolor": _GRID,
            "axes.grid": True,
            "grid.color": _GRID,
            "grid.alpha": 0.6,
            "font.size": 9,
            "axes.titlesize": 12,
        }
    )


def render_all(
    results: list[ModelResult],
    truth: np.ndarray,
    roi_by_model: dict[str, list[float]],
    spend: np.ndarray,
    out: Path,
) -> None:
    _style()
    out.mkdir(parents=True, exist_ok=True)
    names = [r.model.value for r in results]
    by = {r.model.value: r for r in results}

    # 1. attribution error per model (distance from true credit).
    fig, ax = plt.subplots(figsize=(7.8, 4.6))
    errs = [r.error for r in results]
    b = ax.bar(names, errs, color=[_OK if e == min(errs) else _ACCENT for e in errs])
    ax.set(
        ylabel="TV distance from true credit", title="Attribution error vs the true causal credit"
    )
    ax.tick_params(axis="x", rotation=20)
    for bar, e in zip(b, errs, strict=True):
        ax.text(
            bar.get_x() + bar.get_width() / 2, e, f"{e:.3f}", ha="center", va="bottom", fontsize=8
        )
    fig.tight_layout()
    fig.savefig(out / "chart_1.png", dpi=130)
    plt.close(fig)

    # 2. credit by channel: true vs last-touch vs markov.
    fig, ax = plt.subplots(figsize=(7.8, 4.6))
    x = np.arange(len(CHANNELS))
    ax.bar(x - 0.27, truth, 0.27, label="TRUE", color=_COLORS[0])
    ax.bar(
        x, [by["last_touch"].credit[c] for c in CHANNELS], 0.27, label="last_touch", color=_ACCENT
    )
    ax.bar(
        x + 0.27,
        [by["markov_removal"].credit[c] for c in CHANNELS],
        0.27,
        label="markov",
        color=_OK,
    )
    ax.set_xticks(x)
    ax.set_xticklabels(CHANNELS, rotation=20)
    ax.set(ylabel="credit share", title="Channel credit: true vs last-touch vs Markov")
    ax.legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(out / "chart_2.png", dpi=130)
    plt.close(fig)

    # 3. last-touch over/under-credit vs truth.
    fig, ax = plt.subplots(figsize=(7.8, 4.6))
    diff = np.array([by["last_touch"].credit[c] for c in CHANNELS]) - truth
    cols = [_ACCENT if d > 0 else _COLORS[1] for d in diff]
    ax.bar(CHANNELS, diff, color=cols)
    ax.axhline(0, color=_GRID)
    ax.set(
        ylabel="last_touch credit - true credit",
        title="Last-touch over-credits lower-funnel, starves upper-funnel",
    )
    ax.tick_params(axis="x", rotation=20)
    fig.tight_layout()
    fig.savefig(out / "chart_3.png", dpi=130)
    plt.close(fig)

    # 4. ROI by channel: last-touch vs markov (rankings flip).
    fig, ax = plt.subplots(figsize=(7.8, 4.6))
    lt = roi_by_model["last_touch"]
    mk = roi_by_model["markov_removal"]
    ax.bar(x - 0.2, lt, 0.4, label="last_touch ROAS", color=_ACCENT)
    ax.bar(x + 0.2, mk, 0.4, label="markov ROAS", color=_OK)
    ax.set_xticks(x)
    ax.set_xticklabels(CHANNELS, rotation=20)
    ax.set(
        ylabel="ROAS (credit share / spend share)", title="Channel ROI flips by attribution model"
    )
    ax.legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(out / "chart_4.png", dpi=130)
    plt.close(fig)

    # 5. heatmap of per-channel credit across all models + truth.
    fig, ax = plt.subplots(figsize=(7.8, 4.8))
    rows = ["TRUE", *names]
    mat = np.vstack([truth, *[[by[n].credit[c] for c in CHANNELS] for n in names]])
    im = ax.imshow(mat, aspect="auto", cmap="YlOrRd", vmin=0)
    ax.set_xticks(range(len(CHANNELS)))
    ax.set_xticklabels(CHANNELS, rotation=25, ha="right")
    ax.set_yticks(range(len(rows)))
    ax.set_yticklabels(rows)
    ax.set(title="Credit share by model x channel")
    ax.grid(False)
    fig.colorbar(im, ax=ax, label="credit")
    fig.tight_layout()
    fig.savefig(out / "chart_5.png", dpi=130)
    plt.close(fig)

    # 6. spend share vs true credit -- where the money goes vs where value is.
    fig, ax = plt.subplots(figsize=(7.8, 4.6))
    ss = spend / spend.sum()
    ax.bar(x - 0.2, ss, 0.4, label="spend share", color=_COLORS[1])
    ax.bar(x + 0.2, truth, 0.4, label="true value share", color=_OK)
    ax.set_xticks(x)
    ax.set_xticklabels(CHANNELS, rotation=20)
    ax.set(ylabel="share", title="Spend vs true value by channel")
    ax.legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(out / "chart_6.png", dpi=130)
    plt.close(fig)
