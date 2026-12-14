"""Simulador bayesiano exacto del impacto de falsos positivos de detectores de IA en cohortes."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class CohortScenario:
    name: str
    n_students: int
    assignments_per_year: int
    ai_prevalence: float


def compute_bayesian_impact(
    n_students: int,
    assignments_per_year: int,
    ai_prevalence: float,
    tpr: float,
    fpr: float,
) -> dict[str, Any]:
    """Calcula VPP, FDR (falsas acusaciones entre alertas) y riesgo acumulado anual por alumno inocente."""
    p = float(ai_prevalence)
    p_flag_given_ai = float(tpr)
    p_flag_given_human = float(fpr)

    p_flag = p * p_flag_given_ai + (1.0 - p) * p_flag_given_human
    if p_flag <= 0.0:
        ppv = 0.0
    else:
        ppv = (p * p_flag_given_ai) / p_flag
    fdr = 1.0 - ppv

    total_submissions = n_students * assignments_per_year
    honest_submissions = total_submissions * (1.0 - p)
    expected_false_flags = honest_submissions * p_flag_given_human
    expected_true_flags = (total_submissions * p) * p_flag_given_ai

    # Probabilidad de que un estudiante 100 % honesto sufra >= 1 falsa acusación en K entregas
    prob_honest_flagged_once = 1.0 - ((1.0 - p_flag_given_human) ** assignments_per_year)
    honest_students_approx = n_students * (1.0 - p)
    expected_honest_students_hit = honest_students_approx * prob_honest_flagged_once

    return {
        "n_students": n_students,
        "assignments_per_year": assignments_per_year,
        "ai_prevalence": round(p, 4),
        "tpr": round(p_flag_given_ai, 4),
        "fpr": round(p_flag_given_human, 4),
        "positive_predictive_value": round(ppv, 4),
        "false_discovery_rate": round(fdr, 4),
        "false_discovery_pct": round(100.0 * fdr, 2),
        "expected_true_flags_year": round(expected_true_flags, 2),
        "expected_false_flags_year": round(expected_false_flags, 2),
        "prob_honest_student_flagged_at_least_once": round(prob_honest_flagged_once, 4),
        "expected_honest_students_falsely_flagged_year": round(expected_honest_students_hit, 2),
    }
