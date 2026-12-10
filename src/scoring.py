"""Priority scoring, EU AI Act risk gate and recommendation logic.

Formula (docs/methodology.md):

    Priority Score = (0.5 * Value + 0.5 * Feasibility) * Risk-Factor

The risk factor is a hard governance multiplier: a ``prohibited`` use case is
gated to 0.0 regardless of how attractive its business case looks. This mirrors
the fail-closed gate of the sibling project ``hermes-governance-framework``:
an unverifiable / barred obligation is never scored as "go".
"""
from __future__ import annotations

from dataclasses import dataclass

from .models import RiskLevel, UseCase

# --- risk gate -------------------------------------------------------------
RISK_FACTOR: dict[RiskLevel, float] = {
    RiskLevel.minimal: 1.00,
    RiskLevel.limited: 0.90,      # transparency duties
    RiskLevel.high_risk: 0.60,    # Annex III
    RiskLevel.prohibited: 0.00,   # Art. 5 - hard stop / K.O.
}

# Compliance/oversight cost multiplier applied to capex.governance_compliance
# and used as a narrative anchor for the HITL/QMS effort of each risk class.
GOVERNANCE_MULTIPLIER: dict[RiskLevel, float] = {
    RiskLevel.minimal: 1.0,
    RiskLevel.limited: 1.5,
    RiskLevel.high_risk: 4.0,
    RiskLevel.prohibited: 8.0,
}

# --- weights & thresholds --------------------------------------------------
VALUE_WEIGHT = 0.5
FEASIBILITY_WEIGHT = 0.5
QUICK_WIN_THRESHOLD = 3.5      # >= -> Quick Win / Go
STRATEGIC_THRESHOLD = 2.5      # >= -> Strategic Bet, else Defer / Park

REC_QUICK_WIN = "Quick Win / Go"
REC_STRATEGIC = "Strategic Bet"
REC_DEFER = "Defer / Park"
REC_NO_GO = "No-Go / Prohibited"


def _mean(values: list[int]) -> float:
    return sum(values) / len(values)


def value_score(uc: UseCase) -> float:
    d = uc.value
    return _mean([d.financial_potential, d.strategic_fit, d.bottleneck_relief])


def feasibility_score(uc: UseCase) -> float:
    d = uc.feasibility
    return _mean([d.data_readiness, d.technical_complexity, d.org_readiness])


def risk_factor(uc: UseCase) -> float:
    return RISK_FACTOR[uc.risk_level]


def priority_score(uc: UseCase) -> float:
    return (VALUE_WEIGHT * value_score(uc) + FEASIBILITY_WEIGHT * feasibility_score(uc)) * risk_factor(uc)


def recommendation_for(uc: UseCase, priority: float) -> str:
    """Map a priority score + risk class to a strategic recommendation."""
    if uc.risk_level == RiskLevel.prohibited:
        return REC_NO_GO
    if priority >= QUICK_WIN_THRESHOLD:
        return REC_QUICK_WIN
    if priority >= STRATEGIC_THRESHOLD:
        return REC_STRATEGIC
    return REC_DEFER


@dataclass(frozen=True)
class ScoreResult:
    use_case: UseCase
    value: float
    feasibility: float
    risk_factor: float
    priority_score: float
    recommendation: str

    @property
    def gate_blocked(self) -> bool:
        """True when the EU AI Act gate forbids the use case outright."""
        return self.use_case.risk_level == RiskLevel.prohibited


def score(uc: UseCase) -> ScoreResult:
    v = value_score(uc)
    f = feasibility_score(uc)
    p = (VALUE_WEIGHT * v + FEASIBILITY_WEIGHT * f) * risk_factor(uc)
    return ScoreResult(
        use_case=uc,
        value=v,
        feasibility=f,
        risk_factor=risk_factor(uc),
        priority_score=p,
        recommendation=recommendation_for(uc, p),
    )
