# Assumptions Log

Every number in `data/use_cases.yaml` is a **planning assumption**, not a
measured value. This log makes each assumption explicit and traceable, and links
to the real project the anchor is derived from. Change one of these and the
whole portfolio re-computes.

> All monetary values are in EUR. The company is fictional (450 employees,
> German "Mittelstand").

---

## A1 - Fully-loaded internal hourly rate: **65 €/h**

The rate that converts saved hours into money. Includes gross salary, employer
contributions and overhead. Range in German SMEs is roughly 45-90 €/h depending
on role; 65 €/h is a mid-level blended rate for technical/legal support staff.
**Affects:** every benefit line. Change it and all ROIs scale linearly with the
labour component.

## A2 - CAPEX / OPEX component meaning

| Line | Meaning |
|---|---|
| `capex.concept_data` | Conception, process design, data preparation/cleanup |
| `capex.development` | Build, integration, prompt/eval engineering |
| `capex.governance_compliance` | Risk-mgmt system, data governance, logging, QMS, legal review - **base value** before the risk multiplier |
| `capex.change_training` | Change management, training, rollout |
| `opex.inference_hosting` | Model inference / GPU hosting / API calls per year |
| `opex.monitoring_maintenance` | Monitoring, drift handling, upkeep |
| `opex.hitl_review` | Human-in-the-loop control effort per year |

`sensitivity` on the numbers themselves is captured by the scenario cost factor
(A6), so the base values describe the *expected* case only.

## A3 - Adoption ramp: **Y1 60 %, Y2 85 %, Y3 95 %**

Benefit is realised gradually (training, habit change, trust). 60 % in year one
is deliberately conservative - a tool nobody uses saves nothing.

## A4 - Infrastructure cost anchor (technical)

The `opex.inference_hosting` values are anchored to the **local, on-premise**
setup measured in
[`local-rag-rbac`](https://github.com/scopesfrank/local-rag-rbac): a
GTX 1050 Ti (4 GB VRAM) hosting a small local LLM (~1.9 GB Q4) plus a CPU
embedding model, ~1.4 s median retrieval and ~2.5 s median generation per query (see eval_report.json in local-rag-rbac), no cloud egress. Key anchor points:

- **Data sovereignty** by design (no cloud) - the reason a German SME picks
  on-premise in the first place.
- Infrastructure cost = a modest always-on host plus electricity, **not** per-token
  cloud spend.
- Scaling is *configurational* (bigger GPU → bigger model), so hosting cost
  grows in steps, not linearly with usage.

The RAG support case (use case 1) is architecturally the closest match; the
other cases scale this anchor for their domain.

## A5 - Compliance & oversight multipliers (`GOVERNANCE_MULTIPLIER`)

Applied to `capex.governance_compliance`:

| Risk class | Multiplier | Rationale |
|---|---|---|
| `minimal` | ×1.0 | baseline |
| `limited` | ×1.5 | transparency artefacts, notices (Art. 50) |
| `high_risk` | ×4.0 | risk-mgmt system, data governance, logging, human oversight, QMS (Annex III) |
| `prohibited` | ×8.0 | shown for completeness only - the use is barred (Art. 5) |

The high-risk multiplier is informed by the cost of building a *quality
management system*: the automated compliance-automation effort in
[`devsecops-showcase`](https://github.com/scopesfrank/devsecops-showcase)
(Semgrep/Trivy/Checkov gates, secret scanning, evidence artefacts) is the
order-of-magnitude proxy for "continuous, auditable control" rather than a
one-off code review.

## A6 - Scenario factors (sensitivity analysis)

| Scenario | Benefit factor | Cost factor |
|---|---|---|
| Conservative | ×0.65 | ×1.25 |
| Realistic | ×1.00 | ×1.00 |
| Optimistic | ×1.30 | ×0.85 |

Benefit uncertainty is larger than cost uncertainty in AI projects (adoption,
data quality), hence the wider benefit band.

## A7 - Compliance-automation effort (compliance anchor)

CI/CD, security scanning, secret detection and evidence generation are seen as
recurring overhead. `devsecops-showcase` shows the concrete tool chain
(SAST/container/IaC gates + gitleaks pre-commit) that this recurring effort buys.

---

## What is *not* assumed

- **No vendor pricing** is claimed. Hosting figures are self-hosted cost blocks,
  not quotes.
- **No legal certainty.** Risk classes are an engineering reading of the EU AI
  Act; they must be validated against the official text and counsel.
- **No marketing ROI.** Only labour savings + a stated error-reduction number
  are counted; no "increased customer satisfaction" multipliers.

## How to change an assumption

1. Edit the relevant value in `data/use_cases.yaml` (per case) or the constant
   in `src/scoring.py` / `src/roi_calculator.py` (global).
2. Re-run `python -m src.report_generator` and `pytest`.
3. Update the corresponding entry here if the *reasoning* changed.
