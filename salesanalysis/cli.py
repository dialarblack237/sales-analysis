"""``python -m salesanalysis``: generate data, draw charts, write findings."""

from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd

from . import analysis, charts
from .data import generate_sales
from .report import build_findings


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="python -m salesanalysis",
                                description="Exploratory analysis of SYNTHETIC sales data.")
    p.add_argument("--seed", type=int, default=42)
    p.add_argument("--csv", help="analyse this CSV instead of generating synthetic data")
    p.add_argument("--data-out", default="data/sales.csv")
    p.add_argument("--docs", default="docs")
    args = p.parse_args(argv)

    if args.csv:
        df = pd.read_csv(args.csv, parse_dates=["order_date"])
        seed = None
    else:
        df = generate_sales(args.seed)
        out = Path(args.data_out)
        out.parent.mkdir(parents=True, exist_ok=True)
        df.to_csv(out, index=False)
        seed = args.seed
    docs = Path(args.docs)
    paths = charts.make_all(df, docs)
    findings = analysis.compute_findings(df)
    (docs / "findings.md").write_text(build_findings(findings, seed), encoding="utf-8")
    print(f"{len(df)} orders -> {len(paths)} charts and findings.md in {docs}/")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
