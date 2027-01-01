#!/usr/bin/env python3
"""Step 1 — stream the gated Afrivoice_Swahili dataset to 16 kHz mono WAV + JSONL.

Afrivoice is gated (auto-approve) + CC-BY-4.0 and ~268 GB, so we STREAM rather
than snapshot, stop at --max-hours, and resample on the fly. Output matches what
TinyASR's prepare_cuts.py expects:

    {"audio": "data/raw/<id>.wav", "text": "<transcript>", "id": "<id>"}

Accept the dataset terms once (browser, with the account behind HF_TOKEN):
    https://huggingface.co/datasets/DigitalUmuganda/Afrivoice_Swahili
"""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path

# Column-name candidates vary across African speech datasets; probe in order.
TEXT_KEYS = ("text", "sentence", "transcription", "transcript", "normalized_text")
ID_KEYS = ("id", "client_id", "path", "audio_id", "segment_id")


def _first(d: dict, keys: tuple[str, ...]) -> str | None:
    for k in keys:
        v = d.get(k)
        if isinstance(v, str) and v.strip():
            return v
    return None


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dataset", default="DigitalUmuganda/Afrivoice_Swahili")
    ap.add_argument("--split", default="train")
    ap.add_argument("--out-dir", default="data")
    ap.add_argument("--max-hours", type=float, default=50.0, help="0 = all")
    ap.add_argument("--valid-hours", type=float, default=2.0)
    args = ap.parse_args()

    import soundfile as sf
    from datasets import Audio, load_dataset
    from tqdm import tqdm

    token = os.environ.get("HF_TOKEN")
    out = Path(args.out_dir)
    raw = out / "raw"
    raw.mkdir(parents=True, exist_ok=True)

    ds = load_dataset(args.dataset, split=args.split, streaming=True, token=token)
    ds = ds.cast_column("audio", Audio(sampling_rate=16000, mono=True))

    train_f = (out / "train.jsonl").open("w", encoding="utf-8")
    valid_f = (out / "valid.jsonl").open("w", encoding="utf-8")

    budget = args.max_hours * 3600 if args.max_hours else float("inf")
    valid_budget = args.valid_hours * 3600
    secs_total = secs_valid = 0.0
    n = 0

    for i, row in enumerate(tqdm(ds, desc="afrivoice")):
        text = _first(row, TEXT_KEYS)
        if not text:
            continue
        audio = row["audio"]
        wav, sr = audio["array"], audio["sampling_rate"]
        dur = len(wav) / float(sr)
        if dur < 0.3 or dur > 30.0:  # drop junk / over-long
            continue

        rid = _first(row, ID_KEYS) or f"afv_{i:08d}"
        rid = Path(str(rid)).stem.replace("/", "_")
        wpath = raw / f"{rid}.wav"
        sf.write(wpath, wav, 16000, subtype="PCM_16")
        rec = {"audio": str(wpath), "text": text, "id": rid}

        # First valid_hours go to validation, rest to train.
        if secs_valid < valid_budget:
            valid_f.write(json.dumps(rec, ensure_ascii=False) + "\n")
            secs_valid += dur
        else:
            train_f.write(json.dumps(rec, ensure_ascii=False) + "\n")
            secs_total += dur
            n += 1
        if secs_total >= budget:
            break

    train_f.close()
    valid_f.close()
    print(f"\n[done] train={n} clips / {secs_total/3600:.1f}h, "
          f"valid {secs_valid/3600:.1f}h -> {out}/train.jsonl, {out}/valid.jsonl")


if __name__ == "__main__":
    main()
