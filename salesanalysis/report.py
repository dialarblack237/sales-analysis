"""Findings report written from computed numbers (nothing typed by hand)."""

from __future__ import annotations

import calendar

MONTH = lambda n: calendar.month_name[n]  # noqa: E731


def build_findings(f: dict, seed: int | None = None) -> str:
    yrs = f["revenue_by_year"]
    years_txt = ", ".join(f"{y}: {v / 1e6:.1f} M XAF" for y, v in yrs.items())
    yoy = f"{f['yoy_growth_pct']:+.1f}%" if f["yoy_growth_pct"] is not None else "n/a"
    qty_line = ""
    if f["retail_avg_qty_discounted"] and f["retail_avg_qty_full_price"]:
        qty_line = (f"Among Retail orders, discounted ones average {f['retail_avg_qty_discounted']:.2f} units "
                    f"versus {f['retail_avg_qty_full_price']:.2f} at full price.")
    seed_txt = f" (seed {seed})" if seed is not None else ""
    lines = [
        "# Findings",
        "",
        f"> **Synthetic data{seed_txt}.** The dataset comes from `salesanalysis/data.py`, which builds in growth, "
        "seasonality, a weekday effect, a regional mix, online growth and a discount effect. The analysis recovers those "
        "assumptions. These are not market facts about Cameroon.",
        "",
        "## Dataset",
        "",
        f"- {f['orders']:,} orders from {f['first_date']:%Y-%m-%d} to {f['last_date']:%Y-%m-%d}",
        f"- Total revenue {f['revenue'] / 1e6:.1f} M XAF; average order value {f['avg_order_value']:,.0f} XAF",
        f"- Revenue by year: {years_txt} (latest year-over-year change {yoy})",
        "",
        "## Findings",
        "",
        f"1. **Seasonality.** {MONTH(f['peak_month'])} is the strongest month (index {f['peak_month_index']:.2f} "
        f"vs. an average month of 1.00); {MONTH(f['trough_month'])} is the weakest ({f['trough_month_index']:.2f}).",
        f"2. **Category mix.** {f['top_category']} brings {f['top_category_share_pct']:.1f}% of revenue.",
        f"3. **Concentration.** {f['top_product']} alone is {f['top_product_share_pct']:.1f}% of revenue; "
        f"the top 3 products are {f['top3_products_share_pct']:.1f}%; {f['products_for_80pct']} of "
        f"{f['n_products']} products make up 80%.",
        f"4. **Regions.** {f['top2_regions'][0]} and {f['top2_regions'][1]} together account for "
        f"{f['top2_regions_share_pct']:.1f}% of revenue ({f['top_region']} alone {f['top_region_share_pct']:.1f}%).",
        f"5. **Weekdays.** {f['best_weekday']} is the best day (index {f['best_weekday_index']:.2f}), "
        f"{f['worst_weekday']} the weakest ({f['worst_weekday_index']:.2f}).",
        f"6. **Channels.** Online share of revenue rose from {f['online_share_first_quarter_pct']:.1f}% in "
        f"{f['first_quarter']} to {f['online_share_last_quarter_pct']:.1f}% in {f['last_quarter']}.",
        f"7. **Discounts.** {f['discounted_orders_pct']:.1f}% of orders carry a discount, giving up "
        f"{f['discount_revenue_given_up_pct']:.1f}% of list-price revenue. {qty_line}",
        f"8. **Wholesale.** Wholesale is {f['wholesale_orders_pct']:.1f}% of orders but "
        f"{f['wholesale_revenue_pct']:.1f}% of revenue.",
        "",
        "## Caveats",
        "",
        "- The discount comparison is observational; in this synthetic data it exists because the generator adds units to discounted orders.",
        "- Weekday and monthly indices average over only two years.",
        "- Revenue is net of discount, in XAF; there are no costs or margins in the data.",
        "",
    ]
    return "\n".join(lines)
