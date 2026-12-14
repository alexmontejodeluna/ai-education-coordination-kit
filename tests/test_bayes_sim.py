"""Pruebas unitarias de impacto bayesiano, riesgo binomial y simulador de cohortes."""

from __future__ import annotations

from edu_ai_coord.bayes_sim import compute_bayesian_impact


def test_bayesian_ppv_and_fdr_exact() -> None:
    # 10% prevalence, TPR=0.80, FPR=0.10:
    # P(flag) = 0.10*0.80 + 0.90*0.10 = 0.08 + 0.09 = 0.17
    # PPV = 0.08 / 0.17 = 0.470588..., FDR = 0.529411...
    res = compute_bayesian_impact(n_students=100, assignments_per_year=5, ai_prevalence=0.10, tpr=0.80, fpr=0.10)
    assert abs(res["positive_predictive_value"] - 0.4706) < 1e-3
    assert abs(res["false_discovery_rate"] - 0.5294) < 1e-3
    expected_once = 1.0 - (0.90**5)
    assert abs(res["prob_honest_student_flagged_at_least_once"] - expected_once) < 1e-3


def test_zero_fpr_gives_zero_false_flags() -> None:
    res = compute_bayesian_impact(n_students=150, assignments_per_year=6, ai_prevalence=0.10, tpr=0.85, fpr=0.0)
    assert res["false_discovery_pct"] == 0.0
    assert res["expected_false_flags_year"] == 0.0
