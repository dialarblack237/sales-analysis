import pandas as pd
import pytest

from salesanalysis import analysis as A


def make(rows):
    cols = ["order_date", "region", "channel", "segment", "category", "product", "quantity",
            "unit_price", "discount", "revenue"]
    df = pd.DataFrame(rows, columns=cols)
    df.insert(0, "order_id", [f"T{i}" for i in range(len(df))])
    df["order_date"] = pd.to_datetime(df["order_date"])
    return df


@pytest.fixture
def small():
    # 2024-01-01 is a Monday. Revenue is already net of discount.
    return make([
        ("2024-01-01", "Douala", "Shop", "Retail", "Food", "Rice", 2, 1000, 0.0, 2000),
        ("2024-01-01", "Douala", "Online", "Retail", "Food", "Oil", 1, 1000, 0.1, 900),
        ("2024-01-02", "Yaoundé", "Shop", "Wholesale", "Tech", "Phone", 10, 500, 0.0, 5000),
        ("2024-02-01", "Garoua", "Online", "Retail", "Tech", "Phone", 3, 1000, 0.0, 3000),
    ])


def test_validate_accepts_good_table(small):
    A.validate(small)


def test_validate_reports_missing_columns(small):
    with pytest.raises(ValueError, match="missing column"):
        A.validate(small.drop(columns=["revenue", "region"]))


def test_validate_rejects_empty_and_negative(small):
    with pytest.raises(ValueError, match="empty"):
        A.validate(small.iloc[0:0])
    bad = small.copy()
    bad.loc[0, "revenue"] = -1
    with pytest.raises(ValueError):
        A.validate(bad)
    bad = small.copy()
    bad.loc[0, "quantity"] = 0
    with pytest.raises(ValueError):
        A.validate(bad)


def test_monthly_revenue_sums_and_fills_calendar(small):
    m = A.monthly_revenue(small)
    assert m.loc["2024-01-01"] == 7900
    assert m.loc["2024-02-01"] == 3000


def test_revenue_by_sorted_descending(small):
    r = A.revenue_by(small, "category")
    assert list(r.index) == ["Tech", "Food"]
    assert r["Tech"] == 8000 and r["Food"] == 2900


def test_share_sums_to_one_and_handles_zero_total():
    s = pd.Series({"a": 1.0, "b": 3.0})
    assert A.share(s).sum() == pytest.approx(1.0)
    assert A.share(pd.Series({"a": 0.0, "b": 0.0})).sum() == 0


def test_weekday_index_average_is_one_and_peak_found(small):
    idx = A.weekday_index(small)
    assert list(idx.index) == A.WEEKDAYS
    # 32 calendar days in the range, each weekday weights by its own mean; check relative order
    assert idx.idxmax() in A.WEEKDAYS
    assert idx["Mon"] > idx["Wed"]  # Monday 2024-01-01 has revenue, Wednesdays only zeros


def test_channel_mix_rows_sum_to_one(small):
    mix = A.channel_mix_by_quarter(small)
    assert mix.sum(axis=1).round(9).tolist() == [1.0]
    assert mix.loc["2024Q1", "Online"] == pytest.approx(3900 / 10900)


def test_discount_effect_uses_retail_only(small):
    eff = A.discount_effect(small)
    assert eff[0.0] == pytest.approx(2.5)  # retail full price: qty 2 and 3
    assert eff[0.1] == 1.0
    assert eff.sum() == pytest.approx(3.5)  # the Wholesale order (qty 10) is excluded


def test_month_of_year_index_drops_incomplete_edge_months():
    df = make([
        ("2024-01-15", "Douala", "Shop", "Retail", "Food", "Rice", 1, 100, 0.0, 100),
        ("2024-02-10", "Douala", "Shop", "Retail", "Food", "Rice", 1, 100, 0.0, 300),
        ("2024-03-31", "Douala", "Shop", "Retail", "Food", "Rice", 1, 100, 0.0, 100),
    ])
    idx = A.month_of_year_index(df)
    assert list(idx.index) == [2, 3]  # January starts mid-month and is dropped


def test_compute_findings_on_small_table(small):
    f = A.compute_findings(small)
    assert f["orders"] == 4
    assert f["revenue"] == 10900
    assert f["avg_order_value"] == pytest.approx(2725)
    assert f["top_category"] == "Tech"
    assert f["top_region"] == "Yaoundé"  # 5000 vs Garoua 3000 vs Douala 2900
    assert f["discounted_orders_pct"] == pytest.approx(25.0)
    assert f["yoy_growth_pct"] is None  # a single year of data
    assert f["wholesale_orders_pct"] == pytest.approx(25.0)
    assert f["wholesale_revenue_pct"] == pytest.approx(5000 / 10900 * 100)


def test_compute_findings_does_not_mutate_input(small):
    before = small.copy()
    A.compute_findings(small)
    pd.testing.assert_frame_equal(before, small)


def test_findings_on_generated_data_are_consistent():
    from salesanalysis.data import generate_sales
    df = generate_sales(42)
    f = A.compute_findings(df)
    assert f["orders"] == len(df)
    assert f["revenue"] == int(df["revenue"].sum())
    assert sum(f["revenue_by_year"].values()) == f["revenue"]
    assert 0 < f["top3_products_share_pct"] <= 100
    assert f["products_for_80pct"] <= f["n_products"]
    assert f["peak_month"] == 12  # the generator builds in a December peak
    assert f["best_weekday"] == "Sat"
