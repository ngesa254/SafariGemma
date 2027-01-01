#!/usr/bin/env python3
"""Step 6 — WER/CER eval of the exported pack, Lapkei-style JSON output.

Transcribes a held-out set with the `tinyasr` pip package and scores with jiwer.
Default held-out = data/valid.jsonl (from step 1). Add FLEURS/CommonVoice JSONL
to compare against the incumbents (Whisper/NeMo/w2v-bert) on the same sets.

Normalization matches the TinyASR convention: lower-case + strip punctuation for
*_norm; raw for the strict numbers. For Bantu languages CER is the more faithful
metric (see Kipkemboi's Kalenjin writeup / docs/ECOSYSTEM.md).
"""

from __future__ import annotations

import argparse
import json
import re
import string
from pathlib import Path


def normalize(s: str) -> str:
    s = s.lower().strip()
    s = s.translate(str.maketrans("", "", string.punctuation))
    return re.sub(r"\s+", " ", s)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--tzf", required=True)
    ap.add_argument("--vad", default="../../tinyasr-sw/silero_vad.onnx.gz")
    ap.add_argument("--eval-jsonl", default="data/valid.jsonl")
    ap.add_argument("--language", default="sw", help="engine slot (sw for this pack)")
    ap.add_argument("--out-dir", default="eval_results")
    ap.add_argument("--limit", type=int, default=0, help="0 = all")
    args = ap.parse_args()

    import jiwer
    from tinyasr import Model  # requires: pip install --only-binary=:all: tinyasr

    model = Model(args.tzf, vad=args.vad, offline=True, threads=4)
    rows = [json.loads(l) for l in Path(args.eval_jsonl).read_text().splitlines() if l.strip()]
    if args.limit:
        rows = rows[: args.limit]

    refs_n, hyps_n, refs_r, hyps_r, samples = [], [], [], [], []
    for r in rows:
        hyp = model.transcribe(r["audio"], language=args.language).text or ""
        ref = r["text"]
        refs_n.append(normalize(ref)); hyps_n.append(normalize(hyp))
        refs_r.append(ref); hyps_r.append(hyp)
        if len(samples) < 20:
            samples.append({"id": r.get("id"), "ref": ref, "hyp": hyp})

    out = {
        "model": Path(args.tzf).name,
        "eval_set": args.eval_jsonl,
        "n_clips": len(rows),
        "wer_norm_pct": round(jiwer.wer(refs_n, hyps_n) * 100, 2),
        "cer_norm_pct": round(jiwer.cer(refs_n, hyps_n) * 100, 2),
        "wer_strict_pct": round(jiwer.wer(refs_r, hyps_r) * 100, 2),
        "cer_strict_pct": round(jiwer.cer(refs_r, hyps_r) * 100, 2),
        "samples": samples,
    }
    outdir = Path(args.out_dir); outdir.mkdir(parents=True, exist_ok=True)
    dest = outdir / f"eval_{Path(args.eval_jsonl).stem}.json"
    dest.write_text(json.dumps(out, ensure_ascii=False, indent=2))
    print(json.dumps({k: v for k, v in out.items() if k != "samples"}, indent=2))
    print(f"[done] {dest}")


if __name__ == "__main__":
    main()
