import pytest

from salesanalysis import analysis, charts
from salesanalysis.cli import main
from salesanalysis.data import generate_sales
from salesanalysis.report import build_findings

PNG = b"\x89PNG\r\n\x1a\n"


@pytest.fixture(scope="module")
def df():
    return generate_sales(11, end="2024-12-31")


def test_make_all_writes_valid_pngs(df, tmp_path):
    paths = charts.make_all(df, tmp_path / "out")
    assert [p.name for p in paths] == list(charts.CHARTS)
    for p in paths:
        data = p.read_bytes()
        assert data.startswith(PNG) and len(data) > 5_000


def test_make_all_rejects_invalid_table(tmp_path):
    with pytest.raises(ValueError):
        charts.make_all(generate_sales(1, end="2024-02-01").drop(columns=["revenue"]), tmp_path)


def test_report_marks_data_as_synthetic_and_uses_numbers(df):
    f = analysis.compute_findings(df)
    text = build_findings(f, seed=11)
    assert "Synthetic data (seed 11)" in text
    assert f"{f['orders']:,} orders" in text
    assert "## Caveats" in text


def test_report_without_seed_has_no_seed_text(df):
    assert "(seed" not in build_findings(analysis.compute_findings(df), seed=None)


def test_cli_end_to_end(tmp_path, capsys):
    docs, data = tmp_path / "docs", tmp_path / "data" / "s.csv"
    assert main(["--seed", "5", "--docs", str(docs), "--data-out", str(data)]) == 0
    assert data.exists() and (docs / "findings.md").exists()
    assert len(list(docs.glob("*.png"))) == len(charts.CHARTS)
    assert "orders ->" in capsys.readouterr().out


def test_cli_is_deterministic(tmp_path):
    for name in ("a", "b"):
        main(["--seed", "5", "--docs", str(tmp_path / name), "--data-out", str(tmp_path / name / "s.csv")])
    assert (tmp_path / "a" / "s.csv").read_bytes() == (tmp_path / "b" / "s.csv").read_bytes()
    assert (tmp_path / "a" / "findings.md").read_text() == (tmp_path / "b" / "findings.md").read_text()


def test_cli_accepts_user_csv(tmp_path):
    src = tmp_path / "mine.csv"
    generate_sales(2, end="2024-04-30").to_csv(src, index=False)
    assert main(["--csv", str(src), "--docs", str(tmp_path / "d")]) == 0
    assert "(seed" not in (tmp_path / "d" / "findings.md").read_text()
