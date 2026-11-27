"""Pure pandas analysis functions. Each takes the sales table and returns data."""

from __future__ import annotations

import pandas as pd

REQUIRED = ("order_id", "order_date", "region", "channel", "segment", "category", "product",
            "quantity", "unit_price", "discount", "revenue")
WEEKDAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]


def validate(df: pd.DataFrame) -> None:
    missing = [c for c in REQUIRED if c not in df.columns]
    if missing:
        raise ValueError(f"missing column(s): {', '.join(missing)}")
    if df.empty:
        raise ValueError("sales table is empty")
    if (df["revenue"] < 0).any() or (df["quantity"] <= 0).any():
        raise ValueError("revenue must be >= 0 and quantity > 0")


def monthly_revenue(df: pd.DataFrame) -> pd.Series:
    return df.set_index("order_date")["revenue"].resample("MS").sum()


def revenue_by(df: pd.DataFrame, column: str) -> pd.Series:
    return df.groupby(column)["revenue"].sum().sort_values(ascending=False)


def share(series: pd.Series) -> pd.Series:
    total = series.sum()
    return series / total if total else series * 0.0


def weekday_index(df: pd.DataFrame) -> pd.Series:
    """Average daily revenue per weekday, divided by the overall daily average (1.0 = average)."""
    daily = df.groupby("order_date")["revenue"].sum()
    daily = daily.reindex(pd.date_range(daily.index.min(), daily.index.max()), fill_value=0)
    by_day = daily.groupby(daily.index.day_of_week).mean()
    by_day.index = [WEEKDAYS[i] for i in by_day.index]
    return (by_day / daily.mean()).reindex(WEEKDAYS)


def channel_mix_by_quarter(df: pd.DataFrame) -> pd.DataFrame:
    q = df.assign(quarter=df["order_date"].dt.to_period("Q").astype(str))
    table = q.pivot_table(index="quarter", columns="channel", values="revenue", aggfunc="sum", fill_value=0)
    return table.div(table.sum(axis=1), axis=0)


def month_of_year_index(df: pd.DataFrame) -> pd.Series:
    """Seasonality: mean monthly revenue per calendar month / overall mean month (full months only)."""
    m = monthly_revenue(df)
    # drop the first/last month if the data does not cover them completely
    first, last = df["order_date"].min(), df["order_date"].max()
    if first.day != 1:
        m = m.iloc[1:]
    if (last + pd.Timedelta(days=1)).day != 1:
        m = m.iloc[:-1]
    return m.groupby(m.index.month).mean() / m.mean()


def discount_effect(df: pd.DataFrame) -> pd.Series:
    """Mean quantity per order by discount level, Retail segment only (avoids bulk-buyer confounding)."""
    retail = df[df["segment"] == "Retail"]
    return retail.groupby("discount")["quantity"].mean()


def compute_findings(df: pd.DataFrame) -> dict:
    """Headline numbers, all computed from the data passed in."""
    validate(df)
    f: dict = {}
    f["orders"] = int(len(df))
    f["revenue"] = int(df["revenue"].sum())
    f["avg_order_value"] = float(df["revenue"].mean())
    f["first_date"], f["last_date"] = df["order_date"].min(), df["order_date"].max()

    by_year = df.groupby(df["order_date"].dt.year)["revenue"].sum()
    f["revenue_by_year"] = {int(k): int(v) for k, v in by_year.items()}
    years = sorted(by_year.index)
    f["yoy_growth_pct"] = (float((by_year[years[-1]] / by_year[years[-2]] - 1) * 100)
                           if len(years) >= 2 and by_year[years[-2]] else None)

    cat = share(revenue_by(df, "category"))
    f["top_category"], f["top_category_share_pct"] = cat.index[0], float(cat.iloc[0] * 100)
    f["category_share_pct"] = {k: float(v * 100) for k, v in cat.items()}
    prod = share(revenue_by(df, "product"))
    f["top_product"], f["top_product_share_pct"] = prod.index[0], float(prod.iloc[0] * 100)
    f["top3_products_share_pct"] = float(prod.iloc[:3].sum() * 100)
    f["products_for_80pct"] = int((prod.cumsum() < 0.8).sum() + 1)
    f["n_products"] = int(len(prod))

    reg = share(revenue_by(df, "region"))
    f["top_region"], f["top_region_share_pct"] = reg.index[0], float(reg.iloc[0] * 100)
    f["top2_regions"] = list(reg.index[:2])
    f["top2_regions_share_pct"] = float(reg.iloc[:2].sum() * 100)

    wd = weekday_index(df)
    f["best_weekday"], f["best_weekday_index"] = wd.idxmax(), float(wd.max())
    f["worst_weekday"], f["worst_weekday_index"] = wd.idxmin(), float(wd.min())

    moy = month_of_year_index(df)
    f["peak_month"], f["peak_month_index"] = int(moy.idxmax()), float(moy.max())
    f["trough_month"], f["trough_month_index"] = int(moy.idxmin()), float(moy.min())

    mix = channel_mix_by_quarter(df)
    online = mix["Online"] if "Online" in mix else pd.Series(0.0, index=mix.index)
    f["online_share_first_quarter_pct"] = float(online.iloc[0] * 100)
    f["online_share_last_quarter_pct"] = float(online.iloc[-1] * 100)
    f["first_quarter"], f["last_quarter"] = str(mix.index[0]), str(mix.index[-1])

    disc = df["discount"] > 0
    f["discounted_orders_pct"] = float(disc.mean() * 100)
    retail = df[df["segment"] == "Retail"]
    rd = retail["discount"] > 0
    f["retail_avg_qty_discounted"] = float(retail.loc[rd, "quantity"].mean()) if rd.any() else None
    f["retail_avg_qty_full_price"] = float(retail.loc[~rd, "quantity"].mean()) if (~rd).any() else None
    f["discount_revenue_given_up_pct"] = float(
        (df["quantity"] * df["unit_price"] - df["revenue"]).sum() / (df["quantity"] * df["unit_price"]).sum() * 100)

    seg_orders = df["segment"].value_counts(normalize=True) * 100
    seg_rev = share(revenue_by(df, "segment")) * 100
    f["wholesale_orders_pct"] = float(seg_orders.get("Wholesale", 0.0))
    f["wholesale_revenue_pct"] = float(seg_rev.get("Wholesale", 0.0))
    return f
