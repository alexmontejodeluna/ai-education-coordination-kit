"""Pruebas de estilometría, calibración de detectores y reproducibilidad de resultados."""

from __future__ import annotations

import json
from pathlib import Path

from edu_ai_coord.cli import main as cli_main
from edu_ai_coord.detectors import compute_stylometric_features

ROOT = Path(__file__).resolve().parents[1]


def test_stylometric_features_distinguish_uniform_vs_varied_sentences() -> None:
    uniform = (
        "This sentence has six simple words. This sentence has six simple words. "
        "That sentence has six simple words. Here sentence has six simple words."
    )
    varied = (
        "Two words. Meanwhile, a substantially longer analytical paragraph explores multiple interconnected causes "
        "across international regulatory jurisdictions without repeating identical syntactic structures."
    )
    f_uni = compute_stylometric_features(uniform)
    f_var = compute_stylometric_features(varied)
    assert f_var["sentence_len_cv"] > f_uni["sentence_len_cv"]
    assert f_var["ttr"] > f_uni["ttr"]


def test_saved_audit_reproduces_when_present() -> None:
    scored = ROOT / "data" / "detector_audit_corpus_scored.jsonl"
    audit_json = ROOT / "results" / "detector_audit.json"
    if scored.exists() and audit_json.exists():
        data = json.loads(audit_json.read_text(encoding="utf-8"))
        assert data["corpus_size"] == 160
        assert cli_main(["verify-saved", "--corpus", str(scored), "--results-dir", str(ROOT / "results")]) == 0
