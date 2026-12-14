"""Calcula la perplejidad neural local real con Qwen2.5-1.5B (llama-perplexity.exe) y estilometría."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import re
import subprocess
import tempfile
import time

from edu_ai_coord.detectors import compute_stylometric_features

PPL_RE = re.compile(r"Final estimate:\s*PPL\s*=\s*([0-9]+(?:\.[0-9]+)?)", re.IGNORECASE)


def measure_passage_perplexity(ppl_exe: Path, model_path: Path, text: str, threads: int = 10) -> float:
    with tempfile.NamedTemporaryFile("w", suffix=".txt", encoding="utf-8", delete=False) as tf:
        tf.write(text.strip() + "\n")
        tmp_path = Path(tf.name)
    try:
        proc = subprocess.run(
            [
                str(ppl_exe),
                "-m",
                str(model_path),
                "-f",
                str(tmp_path),
                "-t",
                str(threads),
                "-c",
                "32",
                "--chunks",
                "-1",
                "--no-warmup",
            ],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="ignore",
            timeout=90,
        )
        combined = (proc.stdout or "") + "\n" + (proc.stderr or "")
        m = PPL_RE.search(combined)
        if not m:
            raise RuntimeError(f"Could not parse PPL from llama-perplexity output:\n{combined[-500:]}")
        return float(m.group(1))
    finally:
        tmp_path.unlink(missing_ok=True)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--corpus", default="data/detector_audit_corpus.jsonl")
    ap.add_argument("--out", default="data/detector_audit_corpus_scored.jsonl")
    ap.add_argument(
        "--ppl-exe",
        default=r"C:\Users\MSI-PRESTIGE\.gemini\antigravity\scratch\_tools\llama-cpp\llama-perplexity.exe",
    )
    ap.add_argument(
        "--model",
        default=r"C:\Users\MSI-PRESTIGE\.gemini\antigravity\scratch\_tools\models\qwen2.5-1.5b-instruct-q4_k_m.gguf",
    )
    ap.add_argument("--threads", type=int, default=10)
    args = ap.parse_args()

    ppl_exe = Path(args.ppl_exe)
    model_path = Path(args.model)
    rows = [json.loads(line) for line in Path(args.corpus).read_text(encoding="utf-8").splitlines() if line.strip()]

    scored: list[dict] = []
    t_start = time.perf_counter()
    for idx, r in enumerate(rows, start=1):
        t0 = time.perf_counter()
        ppl = measure_passage_perplexity(ppl_exe, model_path, r["text"], threads=args.threads)
        r_out = dict(r)
        r_out["neural_perplexity"] = round(ppl, 4)
        r_out["stylometry"] = compute_stylometric_features(r["text"])
        scored.append(r_out)
        dt = time.perf_counter() - t0
        if idx % 10 == 0 or idx == 1 or idx == len(rows):
            print(f"[ppl] {idx}/{len(rows)} {r['passage_id']} ({r['group']}) -> PPL={ppl:.2f} ({dt:.2f}s)", flush=True)

    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text("\n".join(json.dumps(r, ensure_ascii=False) for r in scored) + "\n", encoding="utf-8")
    print(f"Scored {len(scored)} passages in {time.perf_counter() - t_start:.1f}s -> {out_path}")


if __name__ == "__main__":
    main()
