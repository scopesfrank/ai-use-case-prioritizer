# Changelog

All notable changes to this project are documented in this file. The format is
based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this
project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [1.0.0] - 2026-12-10

Initial public snapshot (sanitized). The repository does not contain any private
commit history - see "Development & provenance" in the README.

### Added
- `src/scoring.py` - priority score `(0.5·Value + 0.5·Feasibility) × Risk-Factor`,
  EU AI Act risk gate with a `prohibited` hard stop, and the strategic
  recommendation bands.
- `src/roi_calculator.py` - 3-year TCO/ROI with payback and a
  conservative/realistic/optimistic sensitivity analysis.
- `src/models.py` - Pydantic models for the portfolio, validated on load.
- `src/visualize.py` - bubble priority matrix and ROI comparison chart (headless).
- `src/report_generator.py` - generates `reports/portfolio_summary.md` + charts.
- `data/use_cases.yaml` - four worked example use cases (RAG support, contract
  review, CV screening, emotion recognition in the call center).
- `docs/methodology.md` and `docs/assumptions_log.md` - scoring logic and every
  financial/technical/compliance assumption, with links to the cost anchors.
- `tests/test_calculations.py` - scoring, prohibited hard stop and ROI tests.
- CI (`.github/workflows/ci.yml`), `gitleaks` pre-commit hook, dependabot.
