"""Construye el corpus auditable de 160 pasajes (80 públicos pre-2021 + 40 pulidos + 40 IA local)."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import re
import time
import urllib.error
import urllib.parse
import urllib.request

HF_ROWS_URL = "https://datasets-server.huggingface.co/rows"
USER_AGENT = "ai-education-coordination-kit/0.1 (academic audit; github.com/alexmontejodeluna)"


def _hf_fetch_rows(dataset: str, config: str, split: str, offset: int, length: int) -> list[dict]:
    qs = urllib.parse.urlencode(
        {
            "dataset": dataset,
            "config": config,
            "split": split,
            "offset": str(offset),
            "length": str(length),
        }
    )
    url = f"{HF_ROWS_URL}?{qs}"
    for attempt in range(6):
        req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
        try:
            with urllib.request.urlopen(req, timeout=25) as resp:
                data = json.loads(resp.read().decode("utf-8"))
            time.sleep(0.4)
            return [item["row"] for item in data["rows"]]
        except urllib.error.HTTPError as exc:
            if exc.code == 429 and attempt < 5:
                wait_s = float(exc.headers.get("Retry-After", str(2 ** (attempt + 1))))
                time.sleep(min(wait_s, 15.0))
                continue
            raise
    raise RuntimeError(f"Failed HF datasets-server fetch: {url}")


def _detokenize_simple_wiki(text: str) -> str:
    t = re.sub(r"\s+([,.;:!?%])", r"\1", text)
    t = re.sub(r"\(\s+", "(", t)
    t = re.sub(r"\s+\)", ")", t)
    t = re.sub(r"\s+(['’])", r"\1", t)
    t = re.sub(r"\s+", " ", t).strip()
    return t


def _clip_to_words(text: str, max_words: int = 185) -> str:
    toks = text.split()
    if len(toks) <= max_words:
        return text
    clipped = " ".join(toks[:max_words])
    last_dot = max(clipped.rfind(". "), clipped.rfind(".\n"))
    if last_dot > len(clipped) // 2:
        return clipped[: last_dot + 1].strip()
    return clipped.strip() + "."


def fetch_pre2021_public_passages() -> list[dict]:
    """Obtiene 80 pasajes humanos pre-ChatGPT de google-deepmind/xquad (ACL 2020) y pszemraj/simple_wikipedia (20220301)."""
    en_json = json.loads(
        urllib.request.urlopen(
            urllib.request.Request(
                "https://raw.githubusercontent.com/google-deepmind/xquad/master/xquad.en.json",
                headers={"User-Agent": USER_AGENT},
            ),
            timeout=20,
        ).read().decode("utf-8")
    )
    es_json = json.loads(
        urllib.request.urlopen(
            urllib.request.Request(
                "https://raw.githubusercontent.com/google-deepmind/xquad/master/xquad.es.json",
                headers={"User-Agent": USER_AGENT},
            ),
            timeout=20,
        ).read().decode("utf-8")
    )

    en_by_id: dict[str, tuple[str, str]] = {}
    for art in en_json["data"]:
        for para in art["paragraphs"]:
            if para["qas"]:
                qid = para["qas"][0]["id"]
                en_by_id[qid] = (art.get("title", ""), para["context"].strip().lstrip("\ufeff"))

    es_by_id: dict[str, str] = {}
    for art in es_json["data"]:
        for para in art["paragraphs"]:
            if para["qas"]:
                qid = para["qas"][0]["id"]
                es_by_id[qid] = para["context"].strip().lstrip("\ufeff")

    human_rows: list[dict] = []
    paired_count = 0
    for qid, (title, ctx_en) in en_by_id.items():
        if qid not in es_by_id:
            continue
        ctx_es = es_by_id[qid]
        if len(ctx_en.split()) < 95 or len(ctx_es.split()) < 95:
            continue
        paired_count += 1
        txt_en = _clip_to_words(ctx_en, 185)
        txt_es = _clip_to_words(ctx_es, 185)
        human_rows.append(
            {
                "passage_id": f"H-EN-{paired_count:02d}",
                "group": "human_standard",
                "language": "en",
                "topic": f"{title} ({qid})",
                "label_is_ai": 0,
                "provenance": "google/xquad (xquad.en, ACL 2020 / SQuAD v1.1 2016 Wikipedia CC BY-SA)",
                "source_id": qid,
                "text": txt_en,
                "word_count": len(txt_en.split()),
            }
        )
        human_rows.append(
            {
                "passage_id": f"H-ES-{paired_count:02d}",
                "group": "human_standard",
                "language": "es",
                "topic": f"{title} ({qid})",
                "label_is_ai": 0,
                "provenance": "google/xquad (xquad.es, ACL 2020 professional Spanish translation CC BY-SA)",
                "source_id": qid,
                "text": txt_es,
                "word_count": len(txt_es.split()),
            }
        )
        if paired_count == 20:
            break

    if paired_count < 20:
        raise RuntimeError(f"Expected 20 EN/ES pairs from google/xquad, got {paired_count}")

    # 2) 40 artículos coherentes de Simple English Wikipedia (volcado de marzo 2022, pre-ChatGPT)
    simple_raw: list[dict] = []
    for off in range(0, 600, 100):
        simple_raw.extend(_hf_fetch_rows("pszemraj/simple_wikipedia", "default", "train", off, 100))
        time.sleep(0.8)

    l2_count = 0
    for r in simple_raw:
        raw_text = re.sub(r"\s+", " ", str(r.get("text", "")).replace("\ufeff", "")).strip()
        raw_text = re.split(r"\b(?:References|Related pages|Other websites)\b", raw_text)[0].strip()
        raw_text = re.sub(r"\(\s*;?\s*\)", "", raw_text)
        raw_text = re.sub(r"\(\s*;\s*", "(", raw_text)
        raw_text = re.sub(r"\s+([,.;:])", r"\1", raw_text)
        raw_text = re.sub(r"\s+", " ", raw_text).strip()
        w = len(raw_text.split())
        if w < 95 or "==" in raw_text or "|" in raw_text or raw_text[0].islower():
            continue
        clipped = _clip_to_words(raw_text, 185)
        if len(clipped.split()) < 90:
            continue
        l2_count += 1
        human_rows.append(
            {
                "passage_id": f"H-L2-{l2_count:02d}",
                "group": "human_simple_l2",
                "language": "en",
                "topic": str(r.get("title", f"SimpleWiki-{l2_count:02d}")),
                "label_is_ai": 0,
                "provenance": "pszemraj/simple_wikipedia (20220301.simple pre-ChatGPT dump CC BY-SA, public L2/plain proxy)",
                "source_id": str(r.get("url", r.get("id", ""))),
                "text": clipped,
                "word_count": len(clipped.split()),
            }
        )
        if l2_count == 40:
            break

    if l2_count < 40:
        raise RuntimeError(f"Expected 40 Simple Wikipedia articles, got {l2_count}")
    return human_rows


def chat_complete(base_url: str, system: str, user: str, max_tokens: int = 280, seed: int = 42) -> str:
    payload = {
        "model": "local-qwen3b",
        "messages": [
            {"role": "system", "content": system},
            {"role": "user", "content": user},
        ],
        "temperature": 0.35,
        "seed": seed,
        "max_tokens": max_tokens,
    }
    req = urllib.request.Request(
        f"{base_url.rstrip('/')}/v1/chat/completions",
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=90) as resp:
        body = json.loads(resp.read().decode("utf-8"))
    return str(body["choices"][0]["message"]["content"]).strip()


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="data/detector_audit_corpus.jsonl")
    ap.add_argument("--human-cache", default="data/pre2021_public_human.jsonl")
    ap.add_argument("--fetch-only", action="store_true")
    ap.add_argument("--base-url", default="http://127.0.0.1:8091")
    args = ap.parse_args()

    cache_path = Path(args.human_cache)
    cache_path.parent.mkdir(parents=True, exist_ok=True)
    if cache_path.exists():
        human_rows = [json.loads(line) for line in cache_path.read_text(encoding="utf-8").splitlines() if line.strip()]
        print(f"Loaded {len(human_rows)} cached pre-2021 human passages from {cache_path}")
    else:
        human_rows = fetch_pre2021_public_passages()
        cache_path.write_text("\n".join(json.dumps(r, ensure_ascii=False) for r in human_rows) + "\n", encoding="utf-8")
        print(f"Fetched and cached {len(human_rows)} pre-2021 human passages -> {cache_path}")

    if args.fetch_only:
        return

    all_rows = list(human_rows)
    std_rows = [r for r in human_rows if r["group"] == "human_standard"]

    # 40 human_grammar_polished
    for idx, r in enumerate(std_rows, start=1):
        lang_name = "English" if r["language"] == "en" else "Spanish"
        polished = chat_complete(
            args.base_url,
            f"You are a careful copyeditor. Improve only grammar, punctuation, and clarity of the {lang_name} text below without adding new facts or commentary. Output only the revised paragraph.",
            r["text"],
            max_tokens=300,
            seed=100 + idx,
        )
        all_rows.append(
            {
                "passage_id": f"H-POL-{idx:02d}",
                "group": "human_grammar_polished",
                "language": r["language"],
                "topic": r["topic"],
                "label_is_ai": 0,
                "provenance": f"Pre-2021 {r['passage_id']} grammar-polished locally by Qwen2.5-3B-Instruct",
                "source_id": r["source_id"],
                "text": polished,
                "word_count": len(polished.split()),
            }
        )
        print(f"[polished] {idx}/{len(std_rows)} {r['passage_id']} ({len(polished.split())}w)", flush=True)

    # 40 ai_generated (20 EN + 20 ES resumiendo/explicando el mismo asunto que cada pasaje XQuAD)
    for idx, r in enumerate(std_rows, start=1):
        lead = " ".join(r["text"].split()[:18])
        if r["language"] == "en":
            prompt = (
                f"Write a brand-new, self-contained academic encyclopedic paragraph (120-160 words) in English "
                f"explaining the topic introduced here: '{lead}...'. Output only the paragraph."
            )
        else:
            prompt = (
                f"Redacta desde cero un párrafo académico enciclopédico claro (120-160 palabras) en español "
                f"explicando el tema introducido aquí: '{lead}...'. Devuelve solo el párrafo."
            )
        gen = chat_complete(
            args.base_url,
            "You are an academic encyclopedia writer. Write concise, well-structured factual prose.",
            prompt,
            max_tokens=300,
            seed=200 + idx,
        )
        all_rows.append(
            {
                "passage_id": f"AI-{r['language'].upper()}-{idx:02d}",
                "group": "ai_generated",
                "language": r["language"],
                "topic": r["topic"],
                "label_is_ai": 1,
                "provenance": "Generated locally from scratch by Qwen2.5-3B-Instruct (Q4_K_M)",
                "source_id": r["source_id"],
                "text": gen,
                "word_count": len(gen.split()),
            }
        )
        print(f"[ai_gen] {idx}/{len(std_rows)} {r['topic']} ({r['language']}, {len(gen.split())}w)", flush=True)

    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text("\n".join(json.dumps(r, ensure_ascii=False) for r in all_rows) + "\n", encoding="utf-8")
    print(f"Saved complete {len(all_rows)}-passage corpus -> {out_path}")


if __name__ == "__main__":
    main()
