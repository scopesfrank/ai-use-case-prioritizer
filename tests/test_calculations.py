"""Unit tests for scoring, the EU AI Act hard-stop and the ROI calculator."""
from __future__ import annotations

import json
from pathlib import Path

import pytest
import yaml
from pydantic import ValidationError

from src.models import RiskLevel, UseCase, load_use_cases
from src.report_generator import build_rows, main as report_main
from src.roi_calculator import ADOPTION, SCENARIOS, _payback_months, compute
from src.scoring import (
    QUICK_WIN_THRESHOLD,
    REC_DEFER,
    REC_NO_GO,
    REC_QUICK_WIN,
    REC_STRATEGIC,
    RISK_FACTOR,
    STRATEGIC_THRESHOLD,
    feasibility_score,
    priority_score,
    recommendation_for,
    score,
    value_score,
)
from src.visualize import band_label, generate_priority_matrix, score_boundary

ROOT = Path(__file__).resolve().parent.parent
USE_CASES = load_use_cases(ROOT / "data" / "use_cases.yaml")
BY_ID = {uc.id: uc for uc in USE_CASES}


# --- data / model ----------------------------------------------------------
def test_four_use_cases_loaded():
    assert len(USE_CASES) == 4
    assert set(BY_ID) == {"rag-support", "contract-review", "cv-screening", "emotion-callcenter"}


def test_risk_levels_as_designed():
    assert BY_ID["rag-support"].risk_level == RiskLevel.limited
    assert BY_ID["contract-review"].risk_level == RiskLevel.limited
    assert BY_ID["cv-screening"].risk_level == RiskLevel.high_risk
    assert BY_ID["emotion-callcenter"].risk_level == RiskLevel.prohibited


# --- scoring ---------------------------------------------------------------
def test_value_feasibility_are_driver_means():
    uc = BY_ID["rag-support"]  # 4/4/4 and 4/4/4
    assert value_score(uc) == pytest.approx(4.0)
    assert feasibility_score(uc) == pytest.approx(4.0)


def test_priority_formula():
    uc = BY_ID["rag-support"]  # (4+4)/2 * 0.90
    assert priority_score(uc) == pytest.approx((0.5 * 4.0 + 0.5 * 4.0) * RISK_FACTOR[RiskLevel.limited])


def test_recommendations_match_design():
    assert score(BY_ID["rag-support"]).recommendation == REC_QUICK_WIN
    assert score(BY_ID["contract-review"]).recommendation == REC_STRATEGIC
    assert score(BY_ID["cv-screening"]).recommendation == REC_DEFER


# --- EU AI Act hard stop ---------------------------------------------------
def test_prohibited_is_hard_stop():
    uc = BY_ID["emotion-callcenter"]
    assert RISK_FACTOR[RiskLevel.prohibited] == 0.0
    assert priority_score(uc) == 0.0
    assert score(uc).recommendation == REC_NO_GO
    assert score(uc).gate_blocked is True


def test_prohibited_hard_stop_ignores_perfect_drivers():
    uc = BY_ID["emotion-callcenter"]
    assert value_score(uc) > 0  # attractive drivers on paper
    assert recommendation_for(uc, 5.0) == REC_NO_GO


def test_non_blocked_cases_are_not_gated():
    assert score(BY_ID["rag-support"]).gate_blocked is False


# --- ROI calculator --------------------------------------------------------
def test_adoption_ramp_values():
    assert ADOPTION == (0.60, 0.85, 0.95)


def test_capex_governance_multiplier_applies():
    uc = BY_ID["cv-screening"]  # high_risk -> x4.0
    roi = compute(uc, SCENARIOS["realistic"])
    expected_capex = (
        uc.capex.concept_data + uc.capex.development
        + uc.capex.governance_compliance * 4.0 + uc.capex.change_training
    )
    assert roi.capex == pytest.approx(expected_capex)


def test_net_benefit_is_benefits_minus_costs():
    roi = compute(BY_ID["rag-support"], SCENARIOS["realistic"])
    assert roi.net_benefit == pytest.approx(roi.total_benefits - roi.total_costs)
    assert roi.total_costs == pytest.approx(roi.capex + 3 * roi.opex_annual)


def test_rag_support_pays_back_within_year_one():
    roi = compute(BY_ID["rag-support"], SCENARIOS["realistic"])
    assert roi.net_benefit > 0
    assert roi.payback_months is not None and roi.payback_months <= 12


def test_cv_screening_is_unattractive():
    roi = compute(BY_ID["cv-screening"], SCENARIOS["realistic"])
    assert roi.net_benefit < 0


def test_scenario_ordering_conservative_lt_optimistic():
    uc = BY_ID["contract-review"]
    cons = compute(uc, SCENARIOS["conservative"]).net_benefit
    real = compute(uc, SCENARIOS["realistic"]).net_benefit
    opti = compute(uc, SCENARIOS["optimistic"]).net_benefit
    assert cons < real < opti


def test_payback_none_when_never_recovers():
    # costs swamp benefits -> payback stays None
    assert _payback_months(capex=1_000_000, opex_annual=100_000, benefits=[1_000, 1_000, 1_000]) is None


# --- priority matrix bounds ------------------------------------------------
def test_matrix_band_uses_scoring_thresholds():
    assert band_label(QUICK_WIN_THRESHOLD) == REC_QUICK_WIN
    assert band_label(QUICK_WIN_THRESHOLD - 0.01) == REC_STRATEGIC
    assert band_label(STRATEGIC_THRESHOLD) == REC_STRATEGIC
    assert band_label(STRATEGIC_THRESHOLD - 0.01) == REC_DEFER
    assert band_label(5.0, RiskLevel.prohibited) == REC_NO_GO


def test_matrix_band_matches_recommendation():
    for uc in USE_CASES:
        res = score(uc)
        assert band_label(res.priority_score, uc.risk_level) == res.recommendation


def test_score_boundary_lies_on_the_threshold():
    for threshold in (QUICK_WIN_THRESHOLD, STRATEGIC_THRESHOLD):
        total = score_boundary(threshold)  # value + feasibility at risk factor 1.0
        feasibility = 3.0
        value = total - feasibility
        assert 0.5 * value + 0.5 * feasibility == pytest.approx(threshold)
    # a limited-risk case (factor 0.90) needs a higher value + feasibility sum
    assert score_boundary(QUICK_WIN_THRESHOLD, 0.90) == pytest.approx(
        2 * QUICK_WIN_THRESHOLD / 0.90
    )


def test_priority_matrix_renders_with_threshold_bands(tmp_path):
    out = generate_priority_matrix(build_rows(USE_CASES), tmp_path / "priority_matrix.png")
    assert out.exists() and out.stat().st_size > 0


# --- loader structure / duplicate validation -------------------------------
def _valid_payload() -> dict:
    """Deep copy of a known-valid use case as a plain dict."""
    return json.loads(json.dumps(BY_ID["rag-support"].model_dump(mode="json")))


def _write_portfolio(tmp_path: Path, data) -> Path:
    path = tmp_path / "use_cases.yaml"
    path.write_text(yaml.safe_dump(data, sort_keys=False), encoding="utf-8")
    return path


def test_loader_rejects_non_mapping_document(tmp_path):
    path = _write_portfolio(tmp_path, [{"id": "rag-support"}])
    with pytest.raises(ValueError, match="mapping at the top level"):
        load_use_cases(path)


def test_loader_rejects_missing_use_cases_key(tmp_path):
    path = _write_portfolio(tmp_path, {"company": {"name": "x"}})
    with pytest.raises(ValueError, match="missing required top-level key 'use_cases'"):
        load_use_cases(path)


def test_loader_rejects_non_list_use_cases(tmp_path):
    path = _write_portfolio(tmp_path, {"use_cases": {"rag-support": {}}})
    with pytest.raises(ValueError, match="'use_cases' must be a list"):
        load_use_cases(path)


def test_loader_rejects_non_mapping_entry(tmp_path):
    path = _write_portfolio(tmp_path, {"use_cases": ["rag-support"]})
    with pytest.raises(ValueError, match=r"use_cases\[0\] must be a mapping"):
        load_use_cases(path)


def test_loader_rejects_missing_id(tmp_path):
    entry = _valid_payload()
    del entry["id"]
    path = _write_portfolio(tmp_path, {"use_cases": [entry]})
    with pytest.raises(ValueError, match=r"use_cases\[0\] must have a non-empty string 'id'"):
        load_use_cases(path)


@pytest.mark.parametrize("bad_id", ["", "   ", None, 42])
def test_loader_rejects_empty_or_non_string_id(tmp_path, bad_id):
    entry = _valid_payload()
    entry["id"] = bad_id
    path = _write_portfolio(tmp_path, {"use_cases": [entry]})
    with pytest.raises(ValueError, match="non-empty string 'id'"):
        load_use_cases(path)


def test_loader_rejects_duplicate_ids(tmp_path):
    first = _valid_payload()
    second = _valid_payload()
    second["name"] = "Second copy"
    path = _write_portfolio(tmp_path, {"use_cases": [first, second]})
    with pytest.raises(ValueError, match="duplicate use case id 'rag-support'"):
        load_use_cases(path)


def test_loader_accepts_minimal_valid_portfolio(tmp_path):
    path = _write_portfolio(tmp_path, {"use_cases": [_valid_payload()]})
    loaded = load_use_cases(path)
    assert [uc.id for uc in loaded] == ["rag-support"]


# --- validation errors on field values -------------------------------------
def test_unknown_risk_level_is_a_validation_error():
    payload = _valid_payload()
    payload["risk_level"] = "existential_risk"
    with pytest.raises(ValidationError):
        UseCase(**payload)


def test_missing_required_field_is_a_validation_error():
    payload = _valid_payload()
    del payload["benefits"]
    with pytest.raises(ValidationError):
        UseCase(**payload)


@pytest.mark.parametrize(
    ("section", "field", "value"),
    [
        ("capex", "concept_data", -1),
        ("capex", "governance_compliance", -0.01),
        ("opex", "hitl_review", -1),
        ("benefits", "hours_saved_annual", -1),
        ("benefits", "error_reduction_annual", -1),
        ("benefits", "hourly_rate_eur", 0),
    ],
)
def test_negative_costs_and_hours_are_rejected(section, field, value):
    payload = _valid_payload()
    payload[section][field] = value
    with pytest.raises(ValidationError):
        UseCase(**payload)


@pytest.mark.parametrize("driver_value", [0, 6])
def test_out_of_range_driver_is_rejected(driver_value):
    payload = _valid_payload()
    payload["value"]["financial_potential"] = driver_value
    with pytest.raises(ValidationError):
        UseCase(**payload)


# --- scenario factors ------------------------------------------------------
def test_scenario_factors_are_the_documented_values():
    assert SCENARIOS["conservative"].benefit_factor == pytest.approx(0.65)
    assert SCENARIOS["conservative"].cost_factor == pytest.approx(1.25)
    assert SCENARIOS["realistic"].benefit_factor == pytest.approx(1.00)
    assert SCENARIOS["realistic"].cost_factor == pytest.approx(1.00)
    assert SCENARIOS["optimistic"].benefit_factor == pytest.approx(1.30)
    assert SCENARIOS["optimistic"].cost_factor == pytest.approx(0.85)


def test_scenario_names_match_their_keys():
    assert {name: sc.name for name, sc in SCENARIOS.items()} == {
        "conservative": "conservative",
        "realistic": "realistic",
        "optimistic": "optimistic",
    }


def test_scenario_factors_scale_costs_and_benefits():
    uc = BY_ID["contract-review"]
    cons = compute(uc, SCENARIOS["conservative"])
    real = compute(uc, SCENARIOS["realistic"])
    opti = compute(uc, SCENARIOS["optimistic"])
    assert cons.capex == pytest.approx(real.capex * 1.25, rel=1e-4)
    assert cons.opex_annual == pytest.approx(real.opex_annual * 1.25, rel=1e-4)
    assert opti.capex == pytest.approx(real.capex * 0.85, rel=1e-4)
    assert opti.opex_annual == pytest.approx(real.opex_annual * 0.85, rel=1e-4)
    assert cons.total_benefits == pytest.approx(real.total_benefits * 0.65, rel=1e-4)
    assert opti.total_benefits == pytest.approx(real.total_benefits * 1.30, rel=1e-4)


def test_roi_and_payback_follow_the_scenario_ordering():
    uc = BY_ID["rag-support"]
    cons = compute(uc, SCENARIOS["conservative"])
    real = compute(uc, SCENARIOS["realistic"])
    opti = compute(uc, SCENARIOS["optimistic"])
    assert cons.roi_pct < real.roi_pct < opti.roi_pct
    assert opti.payback_months is not None and cons.payback_months is not None
    assert opti.payback_months <= real.payback_months <= cons.payback_months


def test_zero_costs_yield_zero_roi_without_division_error():
    payload = _valid_payload()
    payload["risk_level"] = "minimal"
    payload["capex"] = {
        "concept_data": 0,
        "development": 0,
        "governance_compliance": 0,
        "change_training": 0,
    }
    payload["opex"] = {"inference_hosting": 0, "monitoring_maintenance": 0, "hitl_review": 0}
    roi = compute(UseCase(**payload), SCENARIOS["realistic"])
    assert roi.total_costs == 0
    assert roi.roi_pct == 0.0


# --- report generator CLI --------------------------------------------------
def test_cli_rejects_too_many_arguments(capsys, tmp_path):
    code = report_main([str(tmp_path / "a.yaml"), str(tmp_path / "b.yaml")])
    assert code == 2
    assert "at most one use-case file argument" in capsys.readouterr().err


def test_cli_missing_file_returns_2(capsys, tmp_path):
    missing = tmp_path / "does_not_exist.yaml"
    code = report_main([str(missing)])
    assert code == 2
    captured = capsys.readouterr()
    assert "use-case file not found" in captured.err
    assert str(missing) in captured.err


def test_cli_invalid_data_returns_2_without_traceback(capsys, tmp_path):
    path = _write_portfolio(tmp_path, {"use_cases": "not-a-list"})
    code = report_main([str(path)])
    assert code == 2
    captured = capsys.readouterr()
    assert "invalid use-case file" in captured.err
    assert "must be a list" in captured.err
    assert "Traceback" not in captured.err


def test_cli_invalid_field_value_returns_2(capsys, tmp_path):
    entry = _valid_payload()
    entry["risk_level"] = "existential_risk"
    path = _write_portfolio(tmp_path, {"use_cases": [entry]})
    code = report_main([str(path)])
    assert code == 2
    captured = capsys.readouterr()
    assert "invalid use-case file" in captured.err
    assert "Traceback" not in captured.err
