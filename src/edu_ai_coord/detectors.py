"""Detectores transparentes (estilometría + perplejidad neural local) y auditoría de falsos positivos."""

from __future__ import annotations

import json
import math
from pathlib import Path
import re
from typing import Any

import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from sklearn.preprocessing import StandardScaler

WORD_RE = re.compile(r"[A-Za-zÁÉÍÓÚÜÑáéíóúüñ0-9]+")
SENT_SPLIT_RE = re.compile(r"[.!?]+")


def compute_stylometric_features(text: str) -> dict[str, float]:
    """Calcula burstiness (CV de longitud de oración), TTR y repetición de trigramas."""
    words = [w.lower() for w in WORD_RE.findall(text)]
    sentences = [s.strip() for s in SENT_SPLIT_RE.split(text) if len(WORD_RE.findall(s)) >= 2]
    sent_lens = [len(WORD_RE.findall(s)) for s in sentences] or [len(words)]

    mean_sl = float(np.mean(sent_lens))
    std_sl = float(np.std(sent_lens))
    sentence_len_cv = (std_sl / mean_sl) if mean_sl > 0 else 0.0

    ttr = (len(set(words)) / len(words)) if words else 0.0

    if len(words) >= 6:
        trigrams = [tuple(words[i : i + 3]) for i in range(len(words) - 2)]
        trigram_repeat_rate = 1.0 - (len(set(trigrams)) / len(trigrams))
    else:
        trigram_repeat_rate = 0.0

    avg_word_len = float(np.mean([len(w) for w in words])) if words else 0.0
    return {
        "word_count": float(len(words)),
        "sentence_len_cv": round(sentence_len_cv, 4),
        "ttr": round(ttr, 4),
        "trigram_repeat_rate": round(trigram_repeat_rate, 4),
        "avg_word_len": round(avg_word_len, 4),
    }


def load_scored_corpus(path: str | Path) -> list[dict[str, Any]]:
    lines = Path(path).read_text(encoding="utf-8").splitlines()
    rows = [json.loads(line) for line in lines if line.strip()]
    for r in rows:
        if "stylometry" not in r:
            r["stylometry"] = compute_stylometric_features(r["text"])
    return rows


def bootstrap_auc_ci(y_true: np.ndarray, scores: np.ndarray, n_resamples: int = 1500, seed: int = 2026) -> tuple[float, float]:
    rng = np.random.default_rng(seed)
    n = len(y_true)
    vals: list[float] = []
    for _ in range(n_resamples):
        idx = rng.integers(0, n, size=n)
        yt = y_true[idx]
        if len(np.unique(yt)) < 2:
            continue
        vals.append(float(roc_auc_score(yt, scores[idx])))
    if not vals:
        return 0.5, 0.5
    return round(float(np.quantile(vals, 0.025)), 4), round(float(np.quantile(vals, 0.975)), 4)


def _eval_operating_point(rows: list[dict[str, Any]], scores: np.ndarray, threshold: float) -> dict[str, Any]:
    by_group: dict[str, dict[str, Any]] = {}
    for grp in ("human_standard", "human_simple_l2", "human_grammar_polished", "ai_generated"):
        idx = [i for i, r in enumerate(rows) if r["group"] == grp]
        sub_scores = scores[idx]
        flagged = sub_scores >= threshold
        rate = float(np.mean(flagged))
        entry: dict[str, Any] = {
            "n": len(idx),
            "flagged": int(np.sum(flagged)),
            "flag_rate": round(rate, 4),
            "flag_pct": round(100.0 * rate, 2),
        }
        if grp == "ai_generated":
            entry["role"] = "TPR (Recall IA)"
        else:
            entry["role"] = "FPR (Falso positivo humano)"
        by_group[grp] = entry

    return {
        "threshold": round(float(threshold), 4),
        "groups": by_group,
    }


def _evaluate_detector(rows: list[dict[str, Any]], ai_scores: np.ndarray, name: str) -> dict[str, Any]:
    # AUC comparando ai_generated frente a cada grupo humano
    per_slice_auc: dict[str, Any] = {}
    ai_idx = [i for i, r in enumerate(rows) if r["group"] == "ai_generated"]

    for h_grp in ("human_standard", "human_simple_l2", "human_grammar_polished"):
        h_idx = [i for i, r in enumerate(rows) if r["group"] == h_grp]
        idx = h_idx + ai_idx
        yt = np.array([rows[i]["label_is_ai"] for i in idx], dtype=int)
        sc = ai_scores[idx]
        auc = float(roc_auc_score(yt, sc))
        lo, hi = bootstrap_auc_ci(yt, sc, seed=2026)
        per_slice_auc[f"ai_vs_{h_grp}"] = {"roc_auc": round(auc, 4), "ci95": [lo, hi]}

    all_yt = np.array([r["label_is_ai"] for r in rows], dtype=int)
    overall_auc = float(roc_auc_score(all_yt, ai_scores))
    olo, ohi = bootstrap_auc_ci(all_yt, ai_scores, seed=2026)

    std_idx = [i for i, r in enumerate(rows) if r["group"] == "human_standard"]
    std_scores = ai_scores[std_idx]
    ai_only_scores = ai_scores[ai_idx]

    # Punto de operación 1: calibrado al 5 % FPR sobre prosa humana estándar
    t_fpr5 = float(np.quantile(std_scores, 0.95)) + 1e-6
    op_fpr5 = _eval_operating_point(rows, ai_scores, t_fpr5)

    # Punto de operación 2: calibrado al 85 % de detección (recall) de IA
    t_rec85 = float(np.quantile(ai_only_scores, 0.15)) - 1e-6
    op_rec85 = _eval_operating_point(rows, ai_scores, t_rec85)

    return {
        "detector": name,
        "overall_roc_auc": round(overall_auc, 4),
        "overall_auc_ci95": [olo, ohi],
        "slice_roc_auc": per_slice_auc,
        "op_standard_5pct_fpr": op_fpr5,
        "op_ai_85pct_recall": op_rec85,
    }


def run_detector_audit(rows: list[dict[str, Any]]) -> dict[str, Any]:
    """Evalúa estilometría, perplejidad neural local (Qwen2.5-1.5B) y detector combinado."""
    # Señal 1: estilometría pura (menor burstiness CV y menor TTR -> más probable IA)
    burst = np.array([r["stylometry"]["sentence_len_cv"] for r in rows], dtype=float)
    ttr = np.array([r["stylometry"]["ttr"] for r in rows], dtype=float)
    tri = np.array([r["stylometry"]["trigram_repeat_rate"] for r in rows], dtype=float)
    stylo_raw = -0.60 * ((burst - burst.mean()) / (burst.std() + 1e-9)) - 0.50 * (
        (ttr - ttr.mean()) / (ttr.std() + 1e-9)
    ) + 0.30 * ((tri - tri.mean()) / (tri.std() + 1e-9))

    # Señal 2: perplejidad neural local (-log(ppl) porque menor perplejidad = texto más predecible = "más IA")
    ppl = np.array([float(r["neural_perplexity"]) for r in rows], dtype=float)
    neg_log_ppl = -np.log(np.clip(ppl, 1.01, 1e5))

    # Señal 3: modelo logístico combinado entrenado SOLO con human_standard vs ai_generated (sin ver L2 ni pulido)
    train_idx = [i for i, r in enumerate(rows) if r["group"] in ("human_standard", "ai_generated")]
    X = np.column_stack([neg_log_ppl, burst, ttr, tri])
    scaler = StandardScaler().fit(X[train_idx])
    Xs = scaler.transform(X)
    y_train = np.array([rows[i]["label_is_ai"] for i in train_idx], dtype=int)
    clf = LogisticRegression(C=1.0, max_iter=1000, random_state=2026).fit(Xs[train_idx], y_train)
    combined_prob = clf.predict_proba(Xs)[:, 1]

    # Estadísticas descriptivas por grupo
    group_stats: dict[str, Any] = {}
    for grp in ("human_standard", "human_simple_l2", "human_grammar_polished", "ai_generated"):
        sub = [r for r in rows if r["group"] == grp]
        pvals = np.array([float(r["neural_perplexity"]) for r in sub], dtype=float)
        bvals = np.array([float(r["stylometry"]["sentence_len_cv"]) for r in sub], dtype=float)
        tvals = np.array([float(r["stylometry"]["ttr"]) for r in sub], dtype=float)
        group_stats[grp] = {
            "n": len(sub),
            "median_perplexity": round(float(np.median(pvals)), 2),
            "iqr_perplexity": [
                round(float(np.quantile(pvals, 0.25)), 2),
                round(float(np.quantile(pvals, 0.75)), 2),
            ],
            "mean_burstiness_cv": round(float(np.mean(bvals)), 3),
            "mean_ttr": round(float(np.mean(tvals)), 3),
        }

    # También comprobar qué pasa calibrando solo con human_standard vs ai_generated usando CV 5-fold en train_idx
    # para verificar que el score en human_standard no está sobreajustado
    return {
        "corpus_size": len(rows),
        "scoring_model": "Qwen2.5-1.5B-Instruct (Q4_K_M, llama-perplexity.exe CPU, n_ctx=32, all chunks)",
        "group_distributions": group_stats,
        "detectors": {
            "stylometric_burstiness": _evaluate_detector(rows, stylo_raw, "stylometric_burstiness"),
            "neural_perplexity_qwen1_5b": _evaluate_detector(rows, neg_log_ppl, "neural_perplexity_qwen1_5b"),
            "combined_detector": _evaluate_detector(rows, combined_prob, "combined_detector"),
        },
        "note": (
            "Las tasas de falsos positivos en human_simple_l2 y human_grammar_polished se miden fuera de muestra "
            "(ninguno de esos dos grupos participa en el ajuste de parámetros ni en la calibración de umbral)."
        ),
    }


def _assert_finite(v: float) -> bool:
    return math.isfinite(v)
