# Security Policy

## Reporting a vulnerability

Please report suspected vulnerabilities **privately** - do not open a public issue.

- Preferred: GitHub's [private vulnerability reporting](https://github.com/scopesfrank/ai-use-case-prioritizer/security/advisories/new).
- Alternatively, reach out via [LinkedIn](https://linkedin.com/in/scotti-frank).

## Scope

In scope: the scoring, ROI and reporting code under `src/` and its command-line
entry point (`python -m src.report_generator`).

## Design properties relevant to security

- **No network access.** The tool reads a local YAML file and writes local
  reports/charts - no cloud, no API keys, no data egress.
- **Validated input.** `data/use_cases.yaml` is validated by Pydantic models on
  load, so malformed input fails loudly instead of producing silent garbage.
- **Dependency-light by design** (pydantic, PyYAML, matplotlib) to keep the audit
  surface small.

## What this repository is not

This is a **reference implementation** for a portfolio, not a product. It
contains no production code, real customer data or credentials - the example
company and all figures are fictional.

## Not legal advice

The EU AI Act risk classification here is an engineering interpretation. It must
be validated against the official regulation text and qualified counsel before
being relied upon.
