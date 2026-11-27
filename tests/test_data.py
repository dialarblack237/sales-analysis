import pytest

from salesanalysis.data import COLUMNS, REGIONS, CHANNELS, SEGMENTS, DISCOUNTS, generate_sales


def test_same_seed_gives_identical_table():
    a, b = generate_sales(7, end="2024-03-31"), generate_sales(7, end="2024-03-31")
    assert a.equals(b)


def test_different_seed_changes_data():
    assert not generate_sales(1, end="2024-03-31").equals(generate_sales(2, end="2024-03-31"))


def test_schema_and_domains():
    df = generate_sales(3, end="2024-06-30")
    assert list(df.columns) == COLUMNS
    assert df["order_id"].is_unique
    assert set(df["region"]) <= set(REGIONS)
    assert set(df["channel"]) <= set(CHANNELS)
    assert set(df["segment"]) <= set(SEGMENTS)
    assert set(df["discount"]) <= set(DISCOUNTS)


def test_values_are_sane():
    df = generate_sales(3, end="2024-06-30")
    assert (df["quantity"] > 0).all()
    assert (df["unit_price"] >= 50).all()
    assert (df["revenue"] >= 0).all()
    assert df["order_date"].min() >= __import__("pandas").Timestamp("2024-01-01")


def test_revenue_matches_formula():
    df = generate_sales(3, end="2024-03-31")
    expected = (df["quantity"] * df["unit_price"] * (1 - df["discount"])).round()
    assert (df["revenue"] - expected).abs().max() <= 1


def test_rejects_bad_arguments():
    with pytest.raises(ValueError):
        generate_sales(1, start="2024-02-01", end="2024-01-01")
    with pytest.raises(ValueError):
        generate_sales(1, daily_base=0)


def test_single_day_range_works():
    df = generate_sales(5, start="2024-05-04", end="2024-05-04")
    assert (df["order_date"] == "2024-05-04").all()
