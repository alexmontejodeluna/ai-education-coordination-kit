"""CLI para auditar detectores de IA, validar programas modulares y verificar resultados."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

from .bayes_sim import compute_bayesian_impact
from .charts import render_audit_chart
from .detectors import load_scored_corpus, run_detector_audit
from .program_validator import validate_program_yaml


def build_cohort_impact(audit: dict) -> dict:
    """Calcula escenarios bayesianos exactos usando las tasas medidas del detector combinado."""
    det = audit["detectors"]["combined_detector"]
    op = det["op_ai_85pct_recall"]["groups"]
    tpr = float(op["ai_generated"]["flag_rate"])
    fpr_std = float(op["human_standard"]["flag_rate"])
    fpr_l2 = float(op["human_simple_l2"]["flag_rate"])
    fpr_pol = float(op["human_grammar_polished"]["flag_rate"])

    def _pack(n_students: int, k_assign: int, prev: float) -> dict:
        return {
            "commercial_claim_1pct_fpr": compute_bayesian_impact(n_students, k_assign, prev, tpr, 0.01),
            "measured_standard_fpr": compute_bayesian_impact(n_students, k_assign, prev, tpr, fpr_std),
            "measured_l2_fpr": compute_bayesian_impact(n_students, k_assign, prev, tpr, fpr_l2),
            "measured_polished_fpr": compute_bayesian_impact(n_students, k_assign, prev, tpr, fpr_pol),
        }

    return {
        "operating_point_used": "combined_detector @ 85% AI recall",
        "tpr_used": tpr,
        "fp_cohort_30x8_prev10": _pack(30, 8, 0.10),
        "fp_cohort_30x8_prev25": _pack(30, 8, 0.25),
        "business_school_150x6_prev10": _pack(150, 6, 0.10),
        "business_school_150x6_prev25": _pack(150, 6, 0.25),
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="edu-ai-coord")
    sub = parser.add_subparsers(dest="command", required=True)

    p_aud = sub.add_parser("audit-detectors", help="Ejecuta la auditoría reproducible y genera resultados/gráfico.")
    p_aud.add_argument("--corpus", default="data/detector_audit_corpus_scored.jsonl")
    p_aud.add_argument("--results-dir", default="results")
    p_aud.add_argument("--chart", default="assets/detector_false_positives_overview.png")

    p_val = sub.add_parser("validate-program", help="Valida el YAML modular del programa formativo.")
    p_val.add_argument("--yaml", default="program_blueprint/executive_ai_program.yaml")

    p_ver = sub.add_parser("verify-saved", help="Verifica reproducibilidad de results/ frente al corpus.")
    p_ver.add_argument("--corpus", default="data/detector_audit_corpus_scored.jsonl")
    p_ver.add_argument("--results-dir", default="results")

    args = parser.parse_args(argv)

    if args.command == "audit-detectors":
        rows = load_scored_corpus(args.corpus)
        audit = run_detector_audit(rows)
        cohort = build_cohort_impact(audit)
        rdir = Path(args.results_dir)
        rdir.mkdir(parents=True, exist_ok=True)
        (rdir / "detector_audit.json").write_text(json.dumps(audit, indent=2, ensure_ascii=False), encoding="utf-8")
        (rdir / "cohort_impact.json").write_text(json.dumps(cohort, indent=2, ensure_ascii=False), encoding="utf-8")
        render_audit_chart(rows, audit, cohort, args.chart)
        print(f"Saved {rdir / 'detector_audit.json'}, {rdir / 'cohort_impact.json'} and {args.chart}")
        return 0

    if args.command == "validate-program":
        res = validate_program_yaml(args.yaml)
        print(json.dumps(res, indent=2, ensure_ascii=False))
        return 0

    if args.command == "verify-saved":
        rows = load_scored_corpus(args.corpus)
        fresh_audit = run_detector_audit(rows)
        fresh_cohort = build_cohort_impact(fresh_audit)
        rdir = Path(args.results_dir)
        saved_audit = json.loads((rdir / "detector_audit.json").read_text(encoding="utf-8"))
        saved_cohort = json.loads((rdir / "cohort_impact.json").read_text(encoding="utf-8"))
        if fresh_audit != saved_audit or fresh_cohort != saved_cohort:
            print("Mismatch between corpus and saved audit results!", file=sys.stderr)
            return 1
        print("OK: saved detector_audit.json and cohort_impact.json match corpus exactly.")
        return 0

    return 2


if __name__ == "__main__":
    sys.exit(main())
