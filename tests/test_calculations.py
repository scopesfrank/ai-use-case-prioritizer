"""Unit tests for scoring, the EU AI Act hard-stop and the ROI calculator."""
from __future__ import annotations

from pathlib import Path

import pytest

from src.models import RiskLevel, load_use_cases
from src.report_generator import build_rows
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
