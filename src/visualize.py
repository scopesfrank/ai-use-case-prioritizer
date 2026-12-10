"""Chart generation: priority matrix (bubble) and ROI comparison (bars).

Headless (Agg backend) so it runs in CI. Colours scheme:
value = y, feasibility = x, bubble size ~ |3y net benefit|, colour = risk class.
"""
from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

from .models import RiskLevel  # noqa: E402
from .scoring import QUICK_WIN_THRESHOLD, STRATEGIC_THRESHOLD  # noqa: E402

RISK_COLORS: dict[RiskLevel, str] = {
    RiskLevel.minimal: "#2e7d32",
    RiskLevel.limited: "#f9a825",
    RiskLevel.high_risk: "#ef6c00",
    RiskLevel.prohibited: "#c62828",
}
RISK_LABELS: dict[RiskLevel, str] = {
    RiskLevel.minimal: "minimal",
    RiskLevel.limited: "limited (transparency)",
    RiskLevel.high_risk: "high-risk (Annex III)",
    RiskLevel.prohibited: "prohibited (Art. 5)",
}
SCENARIO_ORDER = ("conservative", "realistic", "optimistic")
SCENARIO_COLORS = {"conservative": "#8d9db6", "realistic": "#1f6feb", "optimistic": "#2e7d32"}


def _bubble_sizes(nets: list[float]) -> list[float]:
    peak = max((abs(n) for n in nets), default=1.0) or 1.0
    return [250 + 2200 * (abs(n) / peak) for n in nets]


def generate_priority_matrix(rows: list[dict], out_path: str | Path) -> Path:
    """2x2 bubble chart: feasibility (x) vs value (y)."""
    out_path = Path(out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)

    fig, ax = plt.subplots(figsize=(9.5, 6.4), dpi=150)
    nets = [r["roi"]["realistic"].net_benefit for r in rows]
    sizes = _bubble_sizes(nets)

    for idx, (r, size) in enumerate(zip(rows, sizes)):
        uc = r["uc"]
        color = RISK_COLORS[uc.risk_level]
        ax.scatter(
            r["score"].feasibility, r["score"].value,
            s=size, color=color, alpha=0.55, edgecolors=color, linewidths=1.8, zorder=3,
        )
        # stagger labels vertically so neighbouring bubbles never collide
        dy = 15 if idx % 2 == 0 else -15
        ax.annotate(
            uc.id, (r["score"].feasibility, r["score"].value),
            xytext=(0, dy), textcoords="offset points",
            ha="center", va="bottom" if dy > 0 else "top",
            fontsize=9, fontweight="bold", zorder=4,
        )

    ax.axvline(3.0, color="#999999", linewidth=0.8, linestyle="--", zorder=1)
    ax.axhline(3.0, color="#999999", linewidth=0.8, linestyle="--", zorder=1)

    ax.set_xlim(1.5, 5.3)
    ax.set_ylim(1.5, 5.3)
    ax.set_xlabel("Feasibility  (data / complexity / org readiness)  →", fontsize=11)
    ax.set_ylabel("Business value  (financial / strategic / bottleneck)  →", fontsize=11)
    ax.set_title(
        "AI use-case portfolio - priority matrix\n"
        "bubble size = |3-year net benefit (realistic)|   ·   colour = EU AI Act risk class",
        fontsize=12,
    )

    # quadrant hints
    ax.text(4.9, 4.9, "Quick Win", ha="right", va="top", fontsize=10, color="#2e7d32", alpha=0.7)
    ax.text(1.65, 4.9, "Strategic Bet", ha="left", va="top", fontsize=10, color="#1f6feb", alpha=0.7)
    ax.text(4.9, 1.65, "Low priority", ha="right", va="bottom", fontsize=10, color="#888888", alpha=0.7)
    ax.text(1.65, 1.65, "Park", ha="left", va="bottom", fontsize=10, color="#888888", alpha=0.7)

    present = [rl for rl in RiskLevel if any(r["uc"].risk_level == rl for r in rows)]
    handles = [
        plt.Line2D([0], [0], marker="o", color="w", markerfacecolor=RISK_COLORS[rl],
                   markeredgecolor=RISK_COLORS[rl], markersize=11, label=RISK_LABELS[rl])
        for rl in present
    ]
    ax.legend(handles=handles, loc="lower right", fontsize=9, framealpha=0.9, title="Risk class")

    ax.grid(True, color="#eeeeee", zorder=0)
    fig.tight_layout()
    fig.savefig(out_path)
    plt.close(fig)
    return out_path


def generate_roi_comparison(rows: list[dict], out_path: str | Path) -> Path:
    """Grouped bars: 3-year net benefit per use case across the 3 scenarios."""
    out_path = Path(out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)

    fig, ax = plt.subplots(figsize=(10.5, 6.0), dpi=150)
    n = len(rows)
    width = 0.25
    x = list(range(n))
    for i, scen in enumerate(SCENARIO_ORDER):
        vals = [r["roi"][scen].net_benefit for r in rows]
        offset = (i - 1) * width
        bars = ax.bar([xi + offset for xi in x], vals, width, label=scen, color=SCENARIO_COLORS[scen])
        for b, v in zip(bars, vals):
            ax.annotate(
                f"{v/1000:.0f}k", (b.get_x() + b.get_width() / 2, v),
                ha="center", va="bottom" if v >= 0 else "top", fontsize=8,
            )

    ax.axhline(0, color="#333333", linewidth=0.9)
    ax.set_xticks(x)
    ax.set_xticklabels(
        [f"{r['uc'].id}\n({r['uc'].risk_level.value})" for r in rows], fontsize=9
    )
    ax.set_ylabel("3-year net benefit (EUR)", fontsize=11)
    ax.set_title(
        "3-year net benefit - sensitivity analysis\n"
        "conservative / realistic / optimistic  ·  negative = unattractive",
        fontsize=12,
    )
    ax.legend(title="Scenario", fontsize=9)
    ax.grid(True, axis="y", color="#eeeeee", zorder=0)
    fig.tight_layout()
    fig.savefig(out_path)
    plt.close(fig)
    return out_path


__all__ = [
    "generate_priority_matrix",
    "generate_roi_comparison",
    "QUICK_WIN_THRESHOLD",
    "STRATEGIC_THRESHOLD",
]
