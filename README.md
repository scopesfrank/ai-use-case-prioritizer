🌐 [English](README.md) · [Deutsch](README.de.md)

# ai-use-case-prioritizer

[![CI](https://github.com/scopesfrank/ai-use-case-prioritizer/actions/workflows/ci.yml/badge.svg)](https://github.com/scopesfrank/ai-use-case-prioritizer/actions/workflows/ci.yml)

> **Status: working reference implementation.** Self-contained and runnable; a reference framework
> for prioritisation - **not a production deployment**.

**Strategy, business case, 3-year ROI and EU AI Act governance for an AI
portfolio - as a reproducible, tested calculation, not a slide.**

> **Read-first by design.** Decision makers and hiring managers rarely run code.
> Every result, assumption and chart is readable directly in this README and in
> the auto-generated [`reports/portfolio_summary.md`](reports/portfolio_summary.md).
> The code is the auditable, tested basis underneath.

---

## What this is

A small, transparent framework that answers two questions in one pass:

1. **What should we do first?** - prioritise AI use cases by
   `(0.5 × Value + 0.5 × Feasibility) × EU-AI-Act-risk-factor`.
2. **Does it pay off?** - a 3-year ROI/TCO calculator including the "hidden AI
   costs" most business cases forget (governance setup, human-in-the-loop).

The governance gate is designed the same way a release gate is: an obligation
you cannot satisfy is never reported as a green light. A **prohibited** use case
scores `0.00` and is a hard stop - even with a shining ROI.

---

## Results at a glance (fictional 450-employee mid-sized company)

| Use case | Risk class | Priority | Recommendation | 3y net (realistic) | ROI | Payback |
|---|---|---:|---|---:|---:|---|
| `rag-support` | limited | 3.60 | **Quick Win / Go** | 392.200 € | +330 % | 8 mo. |
| `contract-review` | limited | 3.45 | **Strategic Bet** | 464.800 € | +175 % | 10 mo. |
| `cv-screening` | high_risk | 2.20 | **Defer / Park** | -27.800 € | -8 % | > 36 mo. |
| `emotion-callcenter` | prohibited | 0.00 | **No-Go / Prohibited** | 381.200 € | +91 % | 17 mo. |

The last row is the point: **emotion-callcenter has a great business case and is
still a No-Go** - it is a prohibited practice under EU AI Act Art. 5. Profit does
not buy an exception. `cv-screening` (Annex III high-risk) does not need a ban to
fail: the compliance and human-oversight burden alone pushes the 3-year ROI
negative.

![Priority matrix](reports/charts/priority_matrix.png)

![3-year net benefit, three scenarios](reports/charts/roi_comparison.png)

Full management report with all tables and per-case narratives:
[`reports/portfolio_summary.md`](reports/portfolio_summary.md).

---

## The prioritisation model

```
Priority Score = (0.5 × Business Value + 0.5 × Feasibility) × Risk-Factor
```

- **Business Value** (weight 50 %, 1-5): financial potential, strategic fit,
  bottleneck relief.
- **Feasibility** (weight 50 %, 1-5): data readiness, technical complexity,
  organisational readiness.
- **EU AI Act risk gate** (hard multiplier): `minimal` ×1.00, `limited` ×0.90,
  `high_risk` ×0.60, `prohibited` ×0.00 (**hard stop**).

Bands: ≥ 3.50 → *Quick Win / Go*, 2.50-3.49 → *Strategic Bet*, < 2.50 →
*Defer / Park*, prohibited → *No-Go*.

Everything - weights, gates, ROI method, scenario factors - is documented in
[`docs/methodology.md`](docs/methodology.md); the recurring financial/technical
assumptions are in [`docs/assumptions_log.md`](docs/assumptions_log.md), and every
per-case value lives in [`data/use_cases.yaml`](data/use_cases.yaml).

---

## Quick start

```bash
git clone https://github.com/scopesfrank/ai-use-case-prioritizer
cd ai-use-case-prioritizer
python -m venv .venv
.venv/Scripts/python -m pip install -r requirements.txt -r requirements-dev.txt   # Windows
# Linux/macOS: .venv/bin/python -m pip install -r requirements.txt -r requirements-dev.txt

# run the tests
.venv/Scripts/python -m pytest

# regenerate charts + report from data/use_cases.yaml
.venv/Scripts/python -m src.report_generator
```

No cloud, no API keys. The four example use cases live in
[`data/use_cases.yaml`](data/use_cases.yaml) and are easy to extend.

---

## Repository layout

```
ai-use-case-prioritizer/
├── README.md / README.de.md      # executive summary, embedded charts, results
├── docs/
│   ├── methodology.md            # scoring, weights, EU AI Act gates, ROI method
│   └── assumptions_log.md        # the recurring financial / technical / compliance assumptions
├── data/
│   └── use_cases.yaml            # the 4 worked example use cases
├── src/
│   ├── models.py                 # Pydantic data models / validation
│   ├── scoring.py                # priority score, risk gate, recommendation
│   ├── roi_calculator.py         # 3-year TCO, ROI, payback, sensitivity
│   ├── visualize.py              # priority matrix + ROI comparison charts
│   └── report_generator.py       # writes reports/portfolio_summary.md
├── reports/
│   ├── portfolio_summary.md      # auto-generated management report
│   └── charts/                   # priority_matrix.png, roi_comparison.png
└── tests/
    └── test_calculations.py      # scoring, prohibited hard stop, ROI math
```

---

## Portfolio ecosystem

This repository is the **strategy & governance** layer of a portfolio that shows
the same thread end to end - govern, build, secure:

| Project | Role |
|---|---|
| [**hermes-governance-framework**](https://github.com/scopesfrank/hermes-governance-framework) | Evidence-based governance gates, fail-closed, EU AI Act Art. 50 |
| [**local-rag-rbac**](https://github.com/scopesfrank/local-rag-rbac) | Local RAG with RBAC, fail-closed retrieval gate, evaluation |
| [**devsecops-showcase**](https://github.com/scopesfrank/devsecops-showcase) | DevSecOps pipeline: SAST, container/IaC gates, secret scanning |

The costs in this repo are anchored to real work in those projects: on-premise
inference cost from `local-rag-rbac`, continuous compliance-automation effort
from `devsecops-showcase`, the fail-closed gate philosophy from
`hermes-governance-framework`. See
[`docs/assumptions_log.md`](docs/assumptions_log.md) for the exact references.

---

## Testing

`pytest` covers the scoring math, the **prohibited hard stop**, and the ROI /
payback edge cases:

```bash
.venv/Scripts/python -m pytest -q
```

CI (`.github/workflows/ci.yml`) compiles the sources and runs the test suite on
every push and pull request.

##

## Development & provenance

This project was initially developed in an isolated local environment for
security reasons and is published as a self-contained, sanitized reference
implementation. It contains no real customer data, credentials or internal
paths; the example company and its figures are fictional. Future development is
done incrementally in this repository with public CI.

**Not legal advice.** The EU AI Act risk classification is an engineering
interpretation and must be validated against the official regulation text and
qualified counsel.
