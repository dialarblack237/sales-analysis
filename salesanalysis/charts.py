"""Matplotlib charts. Every function takes the sales table and an output path."""

from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

from . import analysis as A  # noqa: E402

BLUE, ORANGE, GREEN, PINK, GREY = "#0072B2", "#E69F00", "#009E73", "#CC79A7", "#8a8f98"
SYNTH = "SYNTHETIC data (seeded generator), not real sales"
MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


def _style():
    plt.rcParams.update({
        "font.size": 10, "axes.spines.top": False, "axes.spines.right": False,
        "axes.titleweight": "bold", "axes.titlesize": 12, "axes.titlelocation": "left",
        "axes.grid": True, "grid.color": "#e5e7eb", "grid.linewidth": 0.8, "axes.axisbelow": True,
        "figure.facecolor": "white", "axes.facecolor": "white", "savefig.facecolor": "white",
    })


def _finish(fig, path: Path, dpi: int = 130) -> Path:
    fig.text(0.01, 0.005, SYNTH, fontsize=7.5, color=GREY, ha="left", va="bottom")
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=dpi)
    plt.close(fig)
    return path


def _m(x, _pos=None) -> str:
    return f"{x / 1e6:.1f}"


def monthly_revenue_by_year(df: pd.DataFrame, path: Path) -> Path:
    _style()
    m = A.monthly_revenue(df)
    fig, ax = plt.subplots(figsize=(8, 4.2))
    colors = [GREY, BLUE, ORANGE, GREEN]
    for i, (year, s) in enumerate(m.groupby(m.index.year)):
        ax.plot(s.index.month, s.values, marker="o", ms=4, lw=2, color=colors[i % 4], label=str(year))
        ax.annotate(str(year), (s.index.month[-1], s.values[-1]), xytext=(6, 0),
                    textcoords="offset points", color=colors[i % 4], va="center", fontsize=9)
    ax.set_xticks(range(1, 13), MONTHS)
    ax.yaxis.set_major_formatter(_m)
    ax.set_ylabel("Revenue (million XAF)")
    ax.set_title("Monthly revenue: year-end and back-to-school peaks")
    ax.set_xlim(0.7, 12.9)
    return _finish(fig, path)


def category_revenue(df: pd.DataFrame, path: Path) -> Path:
    _style()
    s = A.revenue_by(df, "category").sort_values()
    sh = A.share(s) * 100
    fig, ax = plt.subplots(figsize=(8, 3.6))
    bars = ax.barh(s.index, s.values, color=BLUE)
    for b, p in zip(bars, sh.values):
        ax.text(b.get_width(), b.get_y() + b.get_height() / 2, f"  {p:.1f}%", va="center", fontsize=9)
    ax.xaxis.set_major_formatter(_m)
    ax.set_xlabel("Revenue (million XAF)")
    ax.set_title("Revenue by category")
    ax.set_xlim(0, s.max() * 1.15)
    ax.grid(axis="y", visible=False)
    return _finish(fig, path)


def region_revenue(df: pd.DataFrame, path: Path) -> Path:
    _style()
    s = A.revenue_by(df, "region").sort_values()
    sh = A.share(s) * 100
    fig, ax = plt.subplots(figsize=(8, 3.8))
    bars = ax.barh(s.index, s.values, color=[ORANGE if r in ("Douala", "Yaoundé") else GREY for r in s.index])
    for b, p in zip(bars, sh.values):
        ax.text(b.get_width(), b.get_y() + b.get_height() / 2, f"  {p:.1f}%", va="center", fontsize=9)
    ax.xaxis.set_major_formatter(_m)
    ax.set_xlabel("Revenue (million XAF)")
    ax.set_title("Revenue by region: Douala and Yaoundé dominate")
    ax.set_xlim(0, s.max() * 1.15)
    ax.grid(axis="y", visible=False)
    return _finish(fig, path)


def weekday_pattern(df: pd.DataFrame, path: Path) -> Path:
    _style()
    s = A.weekday_index(df)
    fig, ax = plt.subplots(figsize=(8, 3.8))
    ax.bar(s.index, s.values, color=[ORANGE if v == s.max() else BLUE for v in s.values])
    ax.axhline(1.0, color=GREY, lw=1, ls="--")
    for x, v in zip(s.index, s.values):
        ax.text(x, v + 0.02, f"{v:.2f}", ha="center", fontsize=9)
    ax.set_ylabel("Daily revenue index (1.00 = average day)")
    ax.set_title("Revenue by weekday")
    ax.grid(axis="x", visible=False)
    return _finish(fig, path)


def channel_mix(df: pd.DataFrame, path: Path) -> Path:
    _style()
    mix = A.channel_mix_by_quarter(df)[["Shop", "WhatsApp", "Online"]] * 100
    fig, ax = plt.subplots(figsize=(8, 4))
    bottom = pd.Series(0.0, index=mix.index)
    for col, color in zip(mix.columns, [GREY, GREEN, BLUE]):
        ax.bar(mix.index, mix[col], bottom=bottom, color=color, label=col, width=0.7)
        bottom += mix[col]
    ax.set_ylabel("Share of revenue (%)")
    ax.set_ylim(0, 100)
    ax.set_title("Channel mix by quarter: online keeps growing")
    ax.legend(ncol=3, frameon=False, loc="upper center", bbox_to_anchor=(0.5, -0.12))
    ax.grid(axis="x", visible=False)
    return _finish(fig, path)


def discount_effect(df: pd.DataFrame, path: Path) -> Path:
    _style()
    s = A.discount_effect(df)
    fig, ax = plt.subplots(figsize=(8, 3.8))
    labels = [f"{int(d * 100)}%" if d else "No discount" for d in s.index]
    ax.bar(labels, s.values, color=[GREY] + [BLUE] * (len(s) - 1))
    for i, v in enumerate(s.values):
        ax.text(i, v + 0.01, f"{v:.2f}", ha="center", fontsize=9)
    ax.set_ylabel("Mean units per order (Retail)")
    ax.set_title("Discounted retail orders carry more units")
    ax.grid(axis="x", visible=False)
    return _finish(fig, path)


def top_products(df: pd.DataFrame, path: Path) -> Path:
    _style()
    s = A.revenue_by(df, "product")
    cum = A.share(s).cumsum() * 100
    fig, ax = plt.subplots(figsize=(8, 4.4))
    ax.bar(range(len(s)), s.values, color=BLUE)
    ax.set_xticks(range(len(s)), s.index, rotation=45, ha="right")
    ax.yaxis.set_major_formatter(_m)
    ax.set_ylabel("Revenue (million XAF)")
    ax2 = ax.twinx()
    ax2.plot(range(len(s)), cum.values, color=ORANGE, marker="o", ms=3)
    ax2.set_ylim(0, 105)
    ax2.set_ylabel("Cumulative share (%)")
    ax2.grid(False)
    ax2.spines["right"].set_visible(True)
    ax.set_title("Products ranked by revenue, with cumulative share")
    return _finish(fig, path)


CHARTS = {
    "monthly_revenue.png": monthly_revenue_by_year,
    "category_revenue.png": category_revenue,
    "region_revenue.png": region_revenue,
    "weekday_pattern.png": weekday_pattern,
    "channel_mix.png": channel_mix,
    "discount_effect.png": discount_effect,
    "top_products.png": top_products,
}


def make_all(df: pd.DataFrame, outdir: str | Path) -> list[Path]:
    A.validate(df)
    outdir = Path(outdir)
    return [fn(df, outdir / name) for name, fn in CHARTS.items()]
