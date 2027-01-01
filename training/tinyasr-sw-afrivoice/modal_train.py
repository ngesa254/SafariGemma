#!/usr/bin/env python3
"""One-shot cloud run on Modal (A100): steps 2-6 on GPU, artifacts to a Volume.

Run step 1 (download) locally or as a separate CPU function — 268 GB streams
better off a big-disk CPU box. This runs cuts -> dequant -> finetune -> export ->
eval. Secrets: create a Modal secret `hf` with HF_TOKEN.

    modal run modal_train.py

Mirrors the voicera-africa/modal_*.py pattern already in this repo.
"""

from __future__ import annotations

import modal

CUDA = "12.1.1"
image = (
    modal.Image.from_registry(f"nvidia/cuda:{CUDA}-devel-ubuntu22.04", add_python="3.10")
    .apt_install("git", "ffmpeg", "libsndfile1")
    .pip_install(
        "torch==2.4.1", "torchaudio==2.4.1",
        index_url="https://download.pytorch.org/whl/cu121",
    )
    .run_commands(
        "pip install k2 -f https://k2-fsa.github.io/k2/cuda.html",
        "git clone https://github.com/k2-fsa/icefall.git /icefall",
        "pip install -e /icefall --no-deps",
    )
    .pip_install(
        "lhotse>=1.24", "sentencepiece>=0.2.0", "kaldialign>=0.9", "numpy<2.0",
        "soundfile>=0.12", "librosa>=0.10", "datasets>=2.19",
        "huggingface_hub>=0.24", "tqdm>=4.66", "pyyaml>=6.0", "jiwer>=3.0",
    )
    # ship this runbook + the Telegram training toolkit into the image
    .add_local_dir(".", "/work")
    .add_local_dir("../../tinyasr-train/train", "/toolkit")
    .add_local_dir("../../tinyasr-sw", "/base")
)

app = modal.App("tinyasr-sw-afrivoice")
vol = modal.Volume.from_name("tinyasr-sw-afrivoice", create_if_missing=True)


@app.function(
    image=image,
    gpu="A100",
    timeout=60 * 60 * 24,
    volumes={"/vol": vol},
    secrets=[modal.Secret.from_name("hf")],
)
def train() -> None:
    import os
    import subprocess

    env = dict(os.environ)
    env["TINYASR_TRAIN"] = "/toolkit"
    # point the scripts at the Volume for persistence across runs
    for step in ("02_prepare_cuts.sh", "03_dequantize.sh",
                 "04_finetune.sh", "05_qat_export.sh"):
        print(f"\n===== {step} =====", flush=True)
        subprocess.run(["bash", f"/work/{step}"], cwd="/vol", env=env, check=True)
    subprocess.run(
        ["python", "/work/06_evaluate.py",
         "--tzf", "/vol/exports/tinyasr-sw-afrivoice.tzf.gz",
         "--vad", "/base/silero_vad.onnx.gz", "--out-dir", "/vol/eval_results"],
        cwd="/vol", env=env, check=True,
    )
    vol.commit()
    print(">> done. Pull /vol/exports + /vol/eval_results, then run 07_push_to_hub.py")


@app.local_entrypoint()
def main() -> None:
    train.remote()
