# Methodology

This document explains the *why* behind every number: how the priority score is
built, how the EU AI Act risk gate works, and how the 3-year ROI is calculated.
The financial and technical *assumptions* behind the input data live separately
in [`assumptions_log.md`](assumptions_log.md).

> Engineering interpretation, **not legal advice**. Validate risk classifications
> against the official EU AI Act text and qualified counsel.

---

## 1. The prioritisation model

```
Priority Score = (0.5 × Business Value + 0.5 × Feasibility) × Risk-Factor
```

### Business Value (weight 50 %) - scale 1-5

Mean of three drivers (each rated 1-5 in `data/use_cases.yaml`):

| Driver | Question |
|---|---|
| `financial_potential` | How much money / effort does it save or earn? |
| `strategic_fit` | Does it fit the strategy and scale beyond the pilot? |
| `bottleneck_relief` | Does it take load off a genuine bottleneck resource? |

### Feasibility (weight 50 %) - scale 1-5

Mean of three drivers (5 = easiest):

| Driver | Question |
|---|---|
| `data_readiness` | Is the required data available and of sufficient quality? |
| `technical_complexity` | How hard is integration / technical effort? (5 = simple) |
| `org_readiness` | How large is the change effort (processes, skills, adoption)? |

A driver-mean keeps the model honest: a single 5/5 pillar cannot hide two weak
ones.

### EU AI Act risk gate - a hard multiplier, not a soft score

The risk class is a **governance gate** that multiplies the value/feasibility
core. It is deliberately not a fourth additive dimension, because compliance is
not a trade-off against value - it is a precondition.

| Risk class | Basis | Factor | Effect |
|---|---|---|---|
| `minimal` | no specific obligations | **1.00** | unchanged |
| `limited` | Art. 50 transparency duties | **0.90** | small governance haircut |
| `high_risk` | Annex III (e.g. HR, credit) | **0.60** | compliance/oversight burden |
| `prohibited` | Art. 5 | **0.00** | **hard stop / K.O.** |

`prohibited` forces the score to 0.00 and the recommendation to
**No-Go / Prohibited** regardless of how attractive the business case looks.
This mirrors the fail-closed gate of the sibling project
[`hermes-governance-framework`](https://github.com/scopesfrank/hermes-governance-framework):
an obligation that cannot be satisfied is never reported as a green light.

### Recommendation bands

| Priority Score | Recommendation |
|---|---|
| prohibited | **No-Go / Prohibited** |
| ≥ 3.50 | **Quick Win / Go** |
| 2.50 - 3.49 | **Strategic Bet** |
| < 2.50 | **Defer / Park** |

---

## 2. The 3-year ROI & TCO calculator

```
Priority tells you *what* to look at first. The ROI tells you *whether it pays*.
```

### Cost side

**CAPEX (one-off):** conception & data preparation, development/integration,
*governance & EU AI Act compliance setup* (scaled by the risk class), change &
training.

**OPEX (annual):** inference/API or hosting, monitoring/maintenance/drift, and
**human-in-the-loop (HITL)** oversight effort.

The two "hidden AI costs" that most business cases forget are modelled as
first-class line items: `governance_compliance` (risk-scaled via the
`GOVERNANCE_MULTIPLIER`) and `hitl_review`.

### Benefit side

```
Annual gross benefit = (hours_saved × hourly_rate) + error_reduction
Year-N benefit       = annual gross benefit × adoption[N]
```

Adoption ramp: **Y1 60 %, Y2 85 %, Y3 95 %** - nobody realises the full benefit
in month one.

### Key figures

| Figure | Definition |
|---|---|
| 3-year net benefit | Σ benefits (3 y) − (CAPEX + 3 × OPEX) |
| 3-year ROI | net benefit / (CAPEX + 3 × OPEX) |
| Payback | first month where cumulative net cash flow ≥ CAPEX (else "> 36 mo.") |

### Sensitivity analysis

Every use case is computed in three scenarios:

| Scenario | Benefit factor | Cost factor |
|---|---|---|
| Conservative | ×0.65 | ×1.25 |
| Realistic | ×1.00 | ×1.00 |
| Optimistic | ×1.30 | ×0.85 |

A use case that only "works" in the optimistic scenario is not a Quick Win.
All factors are documented in [`assumptions_log.md`](assumptions_log.md).

---

## 3. Reproducibility

- Inputs are validated on load by Pydantic models (`src/models.py`).
- `python -m src.report_generator` regenerates the charts **and** the report
  from `data/use_cases.yaml` - so charts and report stay in sync; the README tables are maintained by hand and were last verified against the generated report on 2026-12-21.
- The scoring/gate/ROI logic is covered by `tests/test_calculations.py`
  (including the prohibited hard-stop and the payback edge case).
