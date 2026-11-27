# Sales Analysis

Exploratory analysis of retail sales with pandas and Matplotlib: seasonality, product concentration, regions, weekdays, channels and discounts. One command produces seven charts and a findings report.

![CI](https://github.com/dialarblack237/sales-analysis/actions/workflows/ci.yml/badge.svg)
![Python 3.13](https://img.shields.io/badge/python-3.13-blue)
![pandas 3.1](https://img.shields.io/badge/pandas-3.1-150458)
![License: MIT](https://img.shields.io/badge/license-MIT-green)

> **All data here is SYNTHETIC.** It comes from a seeded generator (`salesanalysis/data.py`), not from a real business. The findings show that the analysis recovers the effects built into the generator. They are not facts about any market.

## Features

- Seeded generator of two years of orders (about 12,600 rows): growth, seasonality, weekday pattern, regions, online growth, discounts.
- Pure analysis functions that take a DataFrame and return data (easy to test and reuse).
- Seven charts as PNG, each labelled as synthetic.
- Findings report written from computed numbers, never typed by hand.
- Works on your own CSV with `--csv`.
- 27 pytest tests: hand-checked small tables, generator checks, charts, report, CLI, determinism.

## Charts

| | |
|---|---|
| ![Monthly revenue](docs/monthly_revenue.png) | ![Top products](docs/top_products.png) |
| ![Categories](docs/category_revenue.png) | ![Regions](docs/region_revenue.png) |
| ![Weekdays](docs/weekday_pattern.png) | ![Channels](docs/channel_mix.png) |

Discount effect: [docs/discount_effect.png](docs/discount_effect.png)

## Findings (seed 42)

Full text in [docs/findings.md](docs/findings.md). Highlights from the run:

- 12,635 orders, total revenue 249.2 M XAF, average order 19,720 XAF.
- December is the strongest month (index 1.59); February the weakest (0.79).
- Rice 25kg alone is 27.8% of revenue; 7 of 16 products make up 80%.
- Douala and Yaoundé together bring 59.5% of revenue.
- Online share of revenue rises from 13.1% (2024Q1) to 28.1% (2025Q4).
- Wholesale is 5.1% of orders but 25.6% of revenue.

## Tech Stack

Python 3.13, pandas 3.1.1, numpy 2.5.5, Matplotlib 3.11.2, pytest 9.2.0, GitHub Actions.

## Project Structure

```
sales-analysis/
├── salesanalysis/
│   ├── data.py        # seeded SYNTHETIC generator
│   ├── analysis.py    # pure analysis functions
│   ├── charts.py      # seven Matplotlib charts
│   ├── report.py      # findings.md writer
│   └── cli.py         # python -m salesanalysis
├── tests/             # 27 tests
├── data/sales.csv     # generated (synthetic)
├── docs/              # charts, findings.md, methodology.md
├── scripts/run_analysis.py
├── .github/workflows/ci.yml
└── requirements.txt
```

## Quick Start

```bash
git clone https://github.com/dialarblack237/sales-analysis.git
cd sales-analysis
python -m venv .venv && source .venv/bin/activate    # Windows: .venv\Scripts\activate
pip install -r requirements.txt

python -m salesanalysis                  # generates data, draws charts, writes docs/findings.md
python -m salesanalysis --seed 7         # a different synthetic dataset
python -m salesanalysis --csv your.csv   # analyse your own file
```

Your CSV needs: `order_id, order_date, region, channel, segment, category, product, quantity, unit_price, discount, revenue`.

## Running tests

```bash
python -m pytest
```

Result when written: `27 passed`.

## Roadmap

- [ ] Customer-level analysis (repeat purchases, cohorts)
- [ ] Margin analysis once cost data exists
- [ ] Forecast next quarter (see the planned Prediction Model project)
- [ ] Test on more Python versions in CI (only 3.13 verified so far)

## Author

**Alvares Arcel DIFFOUO**, Douala, Cameroon. GitHub: [@dialarblack237](https://github.com/dialarblack237)

License: MIT (2026).
