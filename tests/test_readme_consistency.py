"""Cross-check the numbers published in README.md / README.de.md and the report.

The READMEs are read-first documentation: their result table must match the
calculation in code. Any divergence (data change, rounding, ROI/scenario fix)
turns these tests red.
"""
from __future__ import annotations

import re
from pathlib import Path

import pytest

from src.models import load_use_cases
from src.report_generator import _eur, _pct, build_rows, render_report

ROOT = Path(__file__).resolve().parent.parent
USE_CASES = load_use_cases(ROOT / "data" / "use_cases.yaml")
ROWS = build_rows(USE_CASES)


def _expected_by_id() -> dict[str, dict[str, str]]:
    expected: dict[str, dict[str, str]] = {}
    for r in ROWS:
        uc = r["uc"]
        s = r["score"]
        roi = r["roi"]["realistic"]
        expected[uc.id] = {
            "risk": uc.risk_level.value,
            "priority": f"{s.priority_score:.2f}",
            "recommendation": f"**{s.recommendation}**",
            "net": _eur(roi.net_benefit),
            "roi": _pct(roi.roi_pct),
            "payback_en": f"{roi.payback_months} mo." if roi.payback_months else "> 36 mo.",
            "payback_de": f"{roi.payback_months} Mon." if roi.payback_months else "> 36 Mon.",
        }
    return expected


def _readme_rows(path: Path) -> dict[str, list[str]]:
    """Parse the 7-column result table rows from a README."""
    rows: dict[str, list[str]] = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.startswith("| `"):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) != 7:
            continue
        rows[cells[0].strip("`")] = cells
    return rows


@pytest.mark.parametrize(
    ("filename", "decimal_comma", "payback_key"),
    [
        ("README.md", False, "payback_en"),
        ("README.de.md", True, "payback_de"),
    ],
)
def test_readme_result_table_matches_calculation(filename, decimal_comma, payback_key):
    expected = _expected_by_id()
    rows = _readme_rows(ROOT / filename)
    assert set(rows) == set(expected), f"{filename}: use-case set differs from data"
    for uc_id, cells in rows.items():
        exp = expected[uc_id]
        priority = exp["priority"].replace(".", ",") if decimal_comma else exp["priority"]
        assert cells[1] == exp["risk"], f"{filename}: risk class mismatch for {uc_id}"
        assert cells[2] == priority, f"{filename}: priority mismatch for {uc_id}"
        assert cells[3] == exp["recommendation"], f"{filename}: recommendation mismatch for {uc_id}"
        assert cells[4] == exp["net"], f"{filename}: 3y net mismatch for {uc_id}"
        assert cells[5] == exp["roi"], f"{filename}: ROI mismatch for {uc_id}"
        assert cells[6] == exp[payback_key], f"{filename}: payback mismatch for {uc_id}"


def test_readme_row_order_matches_report_ranking():
    report = render_report(ROWS)
    section = report.split("## 1. Recommendation at a glance")[1].split("## 2.")[0]
    report_ids = re.findall(r"^\| `([^`]+)`", section, flags=re.MULTILINE)
    assert report_ids, "ranking table not found in rendered report"
    for filename in ("README.md", "README.de.md"):
        assert list(_readme_rows(ROOT / filename)) == report_ids, (
            f"{filename}: row order differs from the report ranking"
        )


def test_committed_report_matches_current_calculation():
    committed = (ROOT / "reports" / "portfolio_summary.md").read_text(encoding="utf-8")
    assert committed == render_report(ROWS), (
        "reports/portfolio_summary.md is stale - run python -m src.report_generator"
    )
