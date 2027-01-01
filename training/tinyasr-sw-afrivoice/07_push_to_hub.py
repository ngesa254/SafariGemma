#!/usr/bin/env python3
"""Step 7 — publish the pack + VAD + eval + model card to your HF repo."""

from __future__ import annotations

import argparse
import os
import shutil
from pathlib import Path


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", required=True, help="e.g. ngesa254/tinyasr-sw-afrivoice")
    ap.add_argument("--tzf", required=True)
    ap.add_argument("--vad", default="../../tinyasr-sw/silero_vad.onnx.gz")
    ap.add_argument("--eval-dir", default="eval_results")
    ap.add_argument("--card", default="MODEL_CARD_TEMPLATE.md")
    ap.add_argument("--private", action="store_true")
    args = ap.parse_args()

    from huggingface_hub import HfApi

    token = os.environ.get("HF_TOKEN")
    if not token:
        raise SystemExit("HF_TOKEN not set (needs WRITE to your repo).")

    stage = Path("exp/hub_stage")
    stage.mkdir(parents=True, exist_ok=True)
    shutil.copy(args.tzf, stage / Path(args.tzf).name)
    shutil.copy(args.vad, stage / "silero_vad.onnx.gz")
    shutil.copy(args.card, stage / "README.md")
    ev = Path(args.eval_dir)
    if ev.is_dir():
        shutil.copytree(ev, stage / "eval_results", dirs_exist_ok=True)

    api = HfApi(token=token)
    api.create_repo(args.repo, repo_type="model", private=args.private, exist_ok=True)
    api.upload_folder(folder_path=str(stage), repo_id=args.repo, repo_type="model")
    print(f"[done] https://huggingface.co/{args.repo}")
    print(">> EDIT the model card: fill WER/CER, keep the required attributions.")


if __name__ == "__main__":
    main()
