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
from pydantic import BaseModel, Field, field_validator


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


class ProcessStepDecisionType(str, Enum):
    """Decision character of a single process step.

    rule_based = regelbasiert, dynamic = dynamisch, creative = kreativ.
    """

    rule_based = "rule_based"
    dynamic = "dynamic"
    creative = "creative"


class ProcessStep(BaseModel):
    """One step of the described target process."""

    id: str = Field(min_length=1)
    description: str = Field(min_length=1)
    decision_type: ProcessStepDecisionType
    volume: int = Field(ge=0)                    # executions per month (planning assumption)


class InputQuality(str, Enum):
    """Structure level of the process input."""

    structured = "structured"
    semi_structured = "semi_structured"
    unstructured = "unstructured"


class InputFormat(str, Enum):
    """Physical/logical form of the process input.

    The planning catalogue names PDF, Mail, Freitext, Scan and Formular;
    ``audio`` is added for telephony input (call recordings).
    """

    pdf = "pdf"
    email = "email"
    free_text = "free_text"
    scan = "scan"
    form = "form"
    audio = "audio"


class InputType(BaseModel):
    """One input class: quality level plus the formats it arrives in."""

    quality: InputQuality
    formats: list[InputFormat] = Field(min_length=1)


class DecisionType(str, Enum):
    """Decision character of the use case as a whole."""

    deterministic = "deterministic"
    dynamic = "dynamic"
    mixed = "mixed"


class KnowledgeSource(BaseModel):
    """A knowledge base the use case depends on."""

    source: str = Field(min_length=1)
    format: str = Field(min_length=1)
    update_frequency: str = Field(min_length=1)
    owner: str = Field(min_length=1)


class IntegrationDirection(str, Enum):
    """Data flow direction of a required integration."""

    inbound = "inbound"
    outbound = "outbound"
    bidirectional = "bidirectional"


class InterfaceType(str, Enum):
    """Technical kind of the required interface."""

    api = "api"
    database = "database"
    file = "file"
    email = "email"
    manual = "manual"


class RequiredIntegration(BaseModel):
    """A system the use case has to connect to."""

    system: str = Field(min_length=1)
    direction: IntegrationDirection
    interface_type: InterfaceType
    available: bool                             # interface already exists today?


class RequirementProfile(BaseModel):
    """Requirement profile of a use case (planning field catalogue, group A).

    Purely additive description of process, volume, input, knowledge,
    integrations, output and tolerance requirements. It does not enter the
    priority score or the ROI calculation (see docs/methodology.md).
    """

    process_steps: list[ProcessStep] = Field(min_length=1)
    volume_per_month: int = Field(ge=0)
    cases_per_month: int = Field(ge=0)
    peak_factor: float = Field(ge=1.0)          # peak load as a multiple of the average
    input_types: list[InputType] = Field(min_length=1)
    decision_type: DecisionType
    knowledge_sources: list[KnowledgeSource]
    required_integrations: list[RequiredIntegration]
    output_channel: str = Field(min_length=1)
    latency_tolerance: str = Field(min_length=1)
    error_tolerance: str = Field(min_length=1)
    languages: list[str] = Field(min_length=1)

    @field_validator("languages")
    @classmethod
    def _iso_639_1_codes(cls, value: list[str]) -> list[str]:
        for code in value:
            if len(code) != 2 or not code.islower() or not code.isalpha():
                raise ValueError(f"language must be a lowercase ISO 639-1 code, got {code!r}")
        return value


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
    requirement_profile: RequirementProfile | None = None


def load_use_cases(path: str | Path) -> list[UseCase]:
    """Load and validate the use-case portfolio from a YAML file.

    Raises ``ValueError`` with a readable message when the document structure is
    wrong (not a mapping, missing or non-list ``use_cases``, entry is not a
    mapping, missing/empty ``id``, duplicate ``id``). Pydantic field errors
    surface as ``ValidationError`` (a ``ValueError`` subclass).
    """
    data = yaml.safe_load(Path(path).read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError(
            f"use-case file must contain a mapping at the top level, got {type(data).__name__}"
        )
    if "use_cases" not in data:
        raise ValueError("missing required top-level key 'use_cases'")
    entries = data["use_cases"]
    if not isinstance(entries, list):
        raise ValueError(f"'use_cases' must be a list, got {type(entries).__name__}")

    seen: set[str] = set()
    for index, entry in enumerate(entries):
        if not isinstance(entry, dict):
            raise ValueError(f"use_cases[{index}] must be a mapping, got {type(entry).__name__}")
        uc_id = entry.get("id")
        if not isinstance(uc_id, str) or not uc_id.strip():
            raise ValueError(f"use_cases[{index}] must have a non-empty string 'id'")
        if uc_id in seen:
            raise ValueError(f"duplicate use case id {uc_id!r} at use_cases[{index}]")
        seen.add(uc_id)

    return [UseCase(**entry) for entry in entries]
