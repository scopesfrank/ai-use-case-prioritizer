"""Data models for AI use-case portfolio entry (Pydantic v2).

Validated views over ``data/use_cases.yaml``. Structure mirrors the
control/manifest catalog of the sibling project ``hermes-governance-framework``
(id, family/domain, risk vocabulary) so the repositories read "wie aus einem
Guss", while the schema itself is local to this repo.
"""
from __future__ import annotations

from enum import Enum
from pathlib import Path

import yaml
from pydantic import BaseModel, Field


class RiskLevel(str, Enum):
    """EU AI Act risk classes used as the governance gate dimension."""

    minimal = "minimal"
    limited = "limited"           # transparency duties (Art. 50)
    high_risk = "high_risk"       # Annex III
    prohibited = "prohibited"     # Art. 5 - hard stop


class ValueDrivers(BaseModel):
    """Business-value drivers, each on a 1-5 ordinal scale."""

    financial_potential: int = Field(ge=1, le=5)
    strategic_fit: int = Field(ge=1, le=5)
    bottleneck_relief: int = Field(ge=1, le=5)


class FeasibilityDrivers(BaseModel):
    """Feasibility drivers, each on a 1-5 ordinal scale (5 = easiest)."""

    data_readiness: int = Field(ge=1, le=5)
    technical_complexity: int = Field(ge=1, le=5)
    org_readiness: int = Field(ge=1, le=5)


class Capex(BaseModel):
    """Initial, one-off investment in EUR."""

    concept_data: float = Field(ge=0)
    development: float = Field(ge=0)
    governance_compliance: float = Field(ge=0)   # scaled by risk class
    change_training: float = Field(ge=0)


class Opex(BaseModel):
    """Recurring annual operating cost in EUR."""

    inference_hosting: float = Field(ge=0)
    monitoring_maintenance: float = Field(ge=0)
    hitl_review: float = Field(ge=0)             # human-in-the-loop effort


class Benefits(BaseModel):
    """Annual gross benefit drivers."""

    hours_saved_annual: float = Field(ge=0)
    hourly_rate_eur: float = Field(gt=0)
    error_reduction_annual: float = Field(default=0.0, ge=0)


class UseCase(BaseModel):
    """A single candidate AI use case in the portfolio."""

    id: str
    name: str
    domain: str
    risk_level: RiskLevel
    risk_rationale: str
    value: ValueDrivers
    feasibility: FeasibilityDrivers
    capex: Capex
    opex: Opex
    benefits: Benefits


def load_use_cases(path: str | Path) -> list[UseCase]:
    """Load and validate the use-case portfolio from a YAML file."""
    data = yaml.safe_load(Path(path).read_text(encoding="utf-8"))
    return [UseCase(**uc) for uc in data["use_cases"]]
