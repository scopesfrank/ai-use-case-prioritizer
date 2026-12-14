🌐 [English](README.md) · [Deutsch](README.de.md)

# ai-use-case-prioritizer

[![CI](https://github.com/scopesfrank/ai-use-case-prioritizer/actions/workflows/ci.yml/badge.svg)](https://github.com/scopesfrank/ai-use-case-prioritizer/actions/workflows/ci.yml)

> **Status: lauffähige Referenzimplementierung.** Eigenständig und lauffähig; ein Referenz-Framework
> zur Priorisierung - **kein Produktiv-Deployment**.

**Strategie, Business Case, 3-Jahres-ROI und EU-AI-Act-Governance für ein
KI-Portfolio - als nachvollziehbare, getestete Rechnung statt als Foliensatz.**

> **Read-First by Design.** Entscheider und Hiring Manager führen selten Code aus.
> Alle Ergebnisse, Annahmen und Grafiken sind direkt in dieser README und im
> automatisch erzeugten [`reports/portfolio_summary.md`](reports/portfolio_summary.md)
> lesbar. Der Code ist die prüfbare, getestete Basis darunter.

---

## Worum es geht

Ein kleines, transparentes Framework, das zwei Fragen in einem Durchlauf
beantwortet:

1. **Was machen wir zuerst?** - Priorisierung der Use Cases über
   `(0,5 × Wert + 0,5 × Machbarkeit) × EU-AI-Act-Risikofaktor`.
2. **Rechnet es sich?** - ein 3-Jahres-ROI-/TCO-Rechner inklusive der „Hidden AI
   Costs", die die meisten Business Cases vergessen (Governance-Setup,
   Human-in-the-Loop).

Das Governance-Gate ist nach demselben Prinzip wie ein Release-Gate gebaut: eine
Pflicht, die man nicht erfüllen kann, wird nie als grünes Licht gemeldet. Ein
**verbotener** (`prohibited`) Use Case erhält `0,00` und ist ein Hard Stop -
selbst mit glänzendem ROI.

---

## Ergebnis auf einen Blick (fiktiver Mittelstand, 450 Mitarbeitende)

| Use Case | Risikoklasse | Priorität | Empfehlung | 3J-Netto (realistisch) | ROI | Amortisation |
|---|---|---:|---|---:|---:|---|
| `rag-support` | limited | 3,60 | **Quick Win / Go** | 392.200 € | +330 % | 8 Mon. |
| `contract-review` | limited | 3,45 | **Strategic Bet** | 464.800 € | +175 % | 10 Mon. |
| `cv-screening` | high_risk | 2,20 | **Defer / Park** | -27.800 € | -8 % | > 36 Mon. |
| `emotion-callcenter` | prohibited | 0,00 | **No-Go / Prohibited** | 381.200 € | +91 % | 17 Mon. |

Die letzte Zeile ist der Punkt: **emotion-callcenter hat einen starken Business
Case und ist trotzdem No-Go** - es ist eine nach EU AI Act Art. 5 verbotene
Praxis. Profit kauft keine Ausnahme. `cv-screening` (Anhang III, hochriskant)
muss nicht verboten werden, um zu scheitern: allein die Compliance- und
Kontrolllast drückt den 3-Jahres-ROI ins Negative.

![Priority Matrix](reports/charts/priority_matrix.png)

![3-Jahres-Nettonutzen, drei Szenarien](reports/charts/roi_comparison.png)

Vollständiger Management-Report mit allen Tabellen und Begründungen je Use Case:
[`reports/portfolio_summary.md`](reports/portfolio_summary.md).

---

## Das Priorisierungsmodell

```
Priority Score = (0,5 × Business Value + 0,5 × Feasibility) × Risk-Faktor
```

- **Business Value** (Gewicht 50 %, 1-5): Finanzpotenzial, strategischer Fit,
  Entlastung von Engpass-Ressourcen.
- **Feasibility** (Gewicht 50 %, 1-5): Datenverfügbarkeit, technische
  Komplexität, organisatorische Readiness.
- **EU-AI-Act-Risiko-Gate** (harter Multiplikator): `minimal` ×1,00,
  `limited` ×0,90, `high_risk` ×0,60, `prohibited` ×0,00 (**Hard Stop**).

Bänder: ≥ 3,50 → *Quick Win / Go*, 2,50-3,49 → *Strategic Bet*, < 2,50 →
*Defer / Park*, prohibited → *No-Go*.

Alle Details - Gewichtungen, Gates, ROI-Methode, Szenariofaktoren - stehen in
[`docs/methodology.md`](docs/methodology.md); die wiederkehrenden finanziellen/technischen
Annahmen in [`docs/assumptions_log.md`](docs/assumptions_log.md), alle Fallwerte
in [`data/use_cases.yaml`](data/use_cases.yaml).

---

## Schnellstart

```bash
git clone https://github.com/scopesfrank/ai-use-case-prioritizer
cd ai-use-case-prioritizer
python -m venv .venv
.venv/Scripts/python -m pip install -r requirements.txt -r requirements-dev.txt   # Windows
# Linux/macOS: .venv/bin/python -m pip install -r requirements.txt -r requirements-dev.txt

# Tests
.venv/Scripts/python -m pytest

# Charts + Report aus data/use_cases.yaml neu erzeugen
.venv/Scripts/python -m src.report_generator
```

Keine Cloud, keine API-Keys. Die vier Beispiel-Use-Cases liegen in
[`data/use_cases.yaml`](data/use_cases.yaml) und sind leicht erweiterbar.

---

## Repository-Struktur

```
ai-use-case-prioritizer/
├── README.md / README.de.md      # Executive Summary, Charts, Ergebnistabelle
├── docs/
│   ├── methodology.md            # Scoring, Gewichtungen, EU-AI-Act-Gates, ROI
│   └── assumptions_log.md        # die wiederkehrenden Finanz-/Technik-/Compliance-Annahmen
├── data/
│   └── use_cases.yaml            # die 4 durchgerechneten Beispiel-Use-Cases
├── src/
│   ├── models.py                 # Pydantic-Datenmodelle / Validierung
│   ├── scoring.py                # Priority Score, Risiko-Gate, Empfehlung
│   ├── roi_calculator.py         # 3-Jahres-TCO, ROI, Payback, Sensitivität
│   ├── visualize.py              # Priority-Matrix + ROI-Vergleichschart
│   └── report_generator.py       # schreibt reports/portfolio_summary.md
├── reports/
│   ├── portfolio_summary.md      # automatisch erzeugter Management-Report
│   └── charts/                   # priority_matrix.png, roi_comparison.png
└── tests/
    └── test_calculations.py      # Scoring, Prohibited-Hard-Stop, ROI-Rechnung
```

---

## Portfolio-Ökosystem

Dieses Repository ist die **Strategie- & Governance-Schicht** eines Portfolios,
das denselben roten Faden durchgängig zeigt - govern, build, secure:

| Projekt | Rolle |
|---|---|
| [**hermes-governance-framework**](https://github.com/scopesfrank/hermes-governance-framework) | Evidenzbasierte Governance-Gates, fail-closed, EU AI Act Art. 50 |
| [**local-rag-rbac**](https://github.com/scopesfrank/local-rag-rbac) | Lokales RAG mit RBAC, fail-closed Retrieval-Gate, Evaluation |
| [**devsecops-showcase**](https://github.com/scopesfrank/devsecops-showcase) | DevSecOps-Pipeline: SAST, Container/IaC-Gates, Secret-Scanning |

Die Kosten dieses Repos sind an reale Arbeit aus diesen Projekten angelehnt:
On-Premise-Inferenzkosten aus `local-rag-rbac`, kontinuierlicher
Compliance-Automatisierungsaufwand aus `devsecops-showcase`, die Fail-Closed-
Gate-Philosophie aus `hermes-governance-framework`. Genaue Verweise:
[`docs/assumptions_log.md`](docs/assumptions_log.md).

---

## Tests

`pytest` deckt die Scoring-Mathematik, den **Prohibited-Hard-Stop** und die
ROI-/Payback-Randfälle ab:

```bash
.venv/Scripts/python -m pytest -q
```

CI (`.github/workflows/ci.yml`) kompiliert die Quellen und führt die Testsuite
bei jedem Push und Pull Request aus.

##

## Entwicklung & Herkunft

Dieses Projekt entstand zunächst in einer isolierten lokalen Umgebung aus
Sicherheitsgründen und wird als in sich geschlossene, sanitisierte
Referenzimplementierung veröffentlicht. Es enthält keine echten Kundendaten,
Zugangsdaten oder internen Pfade; das Beispielunternehmen und seine Zahlen sind
fiktiv. Die Weiterentwicklung erfolgt schrittweise in diesem Repository mit
öffentlicher CI.

**Keine Rechtsberatung.** Die EU-AI-Act-Risikoklassifizierung ist eine
technische Auslegung und muss gegen den offiziellen Verordnungstext und
qualifizierten Rechtsrat geprüft werden.
