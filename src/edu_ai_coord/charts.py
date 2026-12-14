"""Generador de gráficos sobre fondo blanco para la auditoría de detectores y riesgo bayesiano."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np


def render_audit_chart(
    rows: list[dict[str, Any]],
    audit: dict[str, Any],
    cohort_impact: dict[str, Any],
    output_path: str | Path,
) -> Path:
    """Genera 3 paneles legibles en móvil: perplejidad por grupo, pico de FPR y FDR bayesiano."""
    plt.rcParams.update(
        {
            "font.family": "DejaVu Sans",
            "axes.edgecolor": "#cbd5e1",
            "axes.linewidth": 0.9,
        }
    )

    fig, axes = plt.subplots(1, 3, figsize=(16.2, 5.5), dpi=200, facecolor="#ffffff")
    fig.subplots_adjust(top=0.77, bottom=0.19, left=0.055, right=0.975, wspace=0.31)

    fig.suptitle(
        "Por qué sancionar con detectores de texto IA falla en el aula: evidencia empírica",
        fontsize=14.5,
        fontweight="bold",
        color="#0f172a",
        y=0.95,
    )
    fig.text(
        0.5,
        0.885,
        "160 pasajes (80 públicos pre-2021 XQuAD/SimpleWiki + 40 corrección gramatical + 40 IA local) · Perplejidad: Qwen2.5-1.5B",
        ha="center",
        fontsize=9.8,
        color="#475569",
    )

    # --- Panel A: Perplejidad neural por grupo ---
    ax = axes[0]
    ax.set_facecolor("#ffffff")
    groups_order = ["human_standard", "human_simple_l2", "human_grammar_polished", "ai_generated"]
    g_labels = ["Humano\nestándar\n(pre-2021)", "Humano\nsimple/L2\n(pre-2021)", "Humano +\ngramática", "Texto IA\n(Qwen-3B)"]
    g_colors = ["#0284c7", "#f59e0b", "#d97706", "#dc2626"]
    data_box = [
        [float(r["neural_perplexity"]) for r in rows if r["group"] == g]
        for g in groups_order
    ]
    bp = ax.boxplot(
        data_box,
        tick_labels=g_labels,
        patch_artist=True,
        showfliers=False,
        medianprops={"color": "#0f172a", "linewidth": 1.8},
    )
    for patch, c in zip(bp["boxes"], g_colors):
        patch.set_facecolor(c)
        patch.set_alpha(0.75)
        patch.set_edgecolor("#1e293b")
    ax.set_ylabel("Perplejidad neural local (menor = más predecible)", fontsize=9.2, color="#1e293b")
    ax.set_title("A. Perplejidad neural (Qwen2.5-1.5B)", fontsize=11, fontweight="bold", color="#0f172a", pad=10)
    ax.grid(axis="y", linestyle="--", alpha=0.35, color="#94a3b8")
    ax.set_axisbelow(True)
    ax.tick_params(axis="x", labelsize=8.1)

    # --- Panel B: Pico de Falsos Positivos cuando umbral se calibra en prosa estándar ---
    ax = axes[1]
    ax.set_facecolor("#ffffff")
    det = audit["detectors"]["combined_detector"]
    op5 = det["op_standard_5pct_fpr"]["groups"]
    op85 = det["op_ai_85pct_recall"]["groups"]

    h_groups = ["human_standard", "human_simple_l2", "human_grammar_polished"]
    h_labels = ["Humano\nestándar", "Humano\nsimple/L2", "Humano +\ngramática"]
    fpr_op5 = [op5[g]["flag_pct"] for g in h_groups]
    fpr_op85 = [op85[g]["flag_pct"] for g in h_groups]

    x = np.arange(len(h_groups))
    w = 0.34
    b1 = ax.bar(x - w / 2, fpr_op5, width=w, color="#0284c7", label="Calibrado 5% FPR est.", edgecolor="#1e293b", linewidth=0.6)
    b2 = ax.bar(x + w / 2, fpr_op85, width=w, color="#dc2626", label="Calibrado 85% recall IA", edgecolor="#1e293b", linewidth=0.6)
    ax.set_xticks(x)
    ax.set_xticklabels(h_labels, fontsize=8.8)
    ax.set_ylim(0, 108)
    ax.set_ylabel("Falsos positivos humanos (%)", fontsize=9.5, color="#1e293b")
    ax.set_title("B. Explosión de falsos positivos", fontsize=11, fontweight="bold", color="#0f172a", pad=10)
    ax.grid(axis="y", linestyle="--", alpha=0.35, color="#94a3b8")
    ax.set_axisbelow(True)
    ax.legend(frameon=False, fontsize=8.2, loc="upper left")
    for bars in (b1, b2):
        for bar in bars:
            v = bar.get_height()
            ax.text(
                bar.get_x() + bar.get_width() / 2.0,
                v + 2.0,
                f"{v:.1f}%",
                ha="center",
                va="bottom",
                fontsize=8.3,
                fontweight="bold",
                color="#0f172a",
            )

    # --- Panel C: Impacto Bayesiano en Escuela de 150 alumnos (prevalencia 10%) ---
    ax = axes[2]
    ax.set_facecolor("#ffffff")
    bs = cohort_impact["business_school_150x6_prev10"]
    scen_keys = ["commercial_claim_1pct_fpr", "measured_standard_fpr", "measured_l2_fpr", "measured_polished_fpr"]
    scen_labels = ["Promesa\n1% FPR", "Estándar\nmedido", "Perfil L2\nmedido", "Gramática\npulida"]
    fdr_vals = [bs[k]["false_discovery_pct"] for k in scen_keys]
    c_cols = ["#94a3b8", "#0284c7", "#f59e0b", "#dc2626"]
    bars_c = ax.bar(scen_labels, fdr_vals, color=c_cols, width=0.56, edgecolor="#1e293b", linewidth=0.6)
    ax.set_ylim(0, 108)
    ax.set_ylabel("% de alertas que son falsas acusaciones (FDR)", fontsize=9.0, color="#1e293b")
    ax.set_title("C. Falsas acusaciones (150 alumnos, 10% IA)", fontsize=10.6, fontweight="bold", color="#0f172a", pad=10)
    ax.grid(axis="y", linestyle="--", alpha=0.35, color="#94a3b8")
    ax.set_axisbelow(True)
    ax.tick_params(axis="x", labelsize=8.3)
    for bar, v in zip(bars_c, fdr_vals):
        ax.text(
            bar.get_x() + bar.get_width() / 2.0,
            v + 2.0,
            f"{v:.1f}%",
            ha="center",
            va="bottom",
            fontsize=8.6,
            fontweight="bold",
            color="#0f172a",
        )

    fig.text(
        0.5,
        0.025,
        "Humanos pre-ChatGPT: google/xquad (ACL 2020) y pszemraj/simple_wikipedia (20220301, proxy público de L2) · Alejandro Montejo de Luna",
        ha="center",
        fontsize=8.5,
        color="#64748b",
    )

    out = Path(output_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out, dpi=200, facecolor="#ffffff")
    plt.close(fig)
    return out
