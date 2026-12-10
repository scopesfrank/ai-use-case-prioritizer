"""3-year TCO / ROI calculator with payback and sensitivity analysis.

Everything is derived from the validated ``UseCase`` model so the same numbers
that drive the charts also drive the management report. All constants live
here and are documented in ``docs/assumptions_log.md``.
"""
from __future__ import annotations

from dataclasses import dataclass

from .models import UseCase
from .scoring import GOVERNANCE_MULTIPLIER

# Adoption ramp (fraction of the theoretical benefit actually realised).
# Year 1: 60 %, Year 2: 85 %, Year 3: 95 %  (assumption A3)
ADOPTION = (0.60, 0.85, 0.95)

# "Hidden AI costs" are modelled inside capex/opex component names, not as a
# magic surcharge: governance_compliance (risk-scaled) and hitl_review are the
# two most commonly forgotten lines.


@dataclass(frozen=True)
class Scenario:
    name: str
    benefit_factor: float   # scales the gross benefit
    cost_factor: float      # scales capex and opex


SCENARIOS: dict[str, Scenario] = {
    "conservative": Scenario("conservative", benefit_factor=0.65, cost_factor=1.25),
    "realistic": Scenario("realistic", benefit_factor=1.00, cost_factor=1.00),
    "optimistic": Scenario("optimistic", benefit_factor=1.30, cost_factor=0.85),
}


@dataclass
class RoiResult:
    scenario: str
    capex: float
    opex_annual: float
    benefits: list[float]          # gross benefit per year (3 entries)
    total_costs: float             # capex + 3 * opex_annual
    total_benefits: float
    net_benefit: float             # 3-year net
    roi_pct: float
    payback_months: int | None     # None = not within 36 months


def _payback_months(capex: float, opex_annual: float, benefits: list[float]) -> int | None:
    """First month where cumulative net cash flow >= capex (else None)."""
    cumulative = 0.0
    for month in range(1, 37):
        year_index = (month - 1) // 12
        benefit_month = benefits[year_index] / 12.0
        cash = benefit_month - opex_annual / 12.0
        cumulative += cash
        if cumulative >= capex:
            return month
    return None


def compute(uc: UseCase, scenario: Scenario) -> RoiResult:
    """Compute a full 3-year ROI result for one use case under one scenario."""
    gov = GOVERNANCE_MULTIPLIER[uc.risk_level]

    capex = (
        uc.capex.concept_data
        + uc.capex.development
        + uc.capex.governance_compliance * gov
        + uc.capex.change_training
    ) * scenario.cost_factor

    opex_annual = (
        uc.opex.inference_hosting
        + uc.opex.monitoring_maintenance
        + uc.opex.hitl_review
    ) * scenario.cost_factor

    base_annual = (
        uc.benefits.hours_saved_annual * uc.benefits.hourly_rate_eur
        + uc.benefits.error_reduction_annual
    )
    benefits = [base_annual * adoption * scenario.benefit_factor for adoption in ADOPTION]

    total_costs = capex + 3 * opex_annual
    total_benefits = sum(benefits)
    net_benefit = total_benefits - total_costs
    roi_pct = (net_benefit / total_costs * 100.0) if total_costs else 0.0

    return RoiResult(
        scenario=scenario.name,
        capex=round(capex, 2),
        opex_annual=round(opex_annual, 2),
        benefits=[round(b, 2) for b in benefits],
        total_costs=round(total_costs, 2),
        total_benefits=round(total_benefits, 2),
        net_benefit=round(net_benefit, 2),
        roi_pct=round(roi_pct, 1),
        payback_months=_payback_months(capex, opex_annual, benefits),
    )


def compute_all_scenarios(uc: UseCase) -> dict[str, RoiResult]:
    """Sensitivity analysis: conservative / realistic / optimistic."""
    return {name: compute(uc, sc) for name, sc in SCENARIOS.items()}
