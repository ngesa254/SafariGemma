#!/usr/bin/env bash
# Step 4 — continue fine-tune the dequantized Swahili Zapformer on Afrivoice.
# Keeps the base pack's tokenizer; uses --partial-init so training-only heads are
# initialized while compatible encoder/decoder tensors load from the base.
set -euo pipefail
HERE=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
cd "$HERE"
set -a; [ -f .env ] && . ./.env; set +a
TINYASR_TRAIN=${TINYASR_TRAIN:-../../tinyasr-train/train}

# Resolve the dequantized init checkpoint (either extension).
INIT_CKPT="$PWD/exp/float_init/model.safetensors"
[ -f "$INIT_CKPT" ] || INIT_CKPT="$PWD/exp/float_init/model.pt"
TOK_DIR="$PWD/exp/float_init/tokenizer"

: "${INIT_CKPT:?missing dequantized checkpoint — run 03_dequantize.sh}"
[ -d "$TOK_DIR" ] || { echo "missing tokenizer at $TOK_DIR"; exit 1; }

echo ">> dry-run first (prints the exact trainer command, no exp dir created):"
EXP_DIR="$PWD/exp/finetune" INIT_CKPT="$INIT_CKPT" TOK_DIR="$TOK_DIR" \
MIX_JSON="$PWD/data/mix.json" DEV_CUTS="$PWD/data/valid.jsonl.gz" \
MODEL_LANGS=sw GPUS="${GPUS:-0}" \
START_STEP="${START_STEP:-1000}" END_STEP="${END_STEP:-6000}" \
COOLDOWN_STEPS="${COOLDOWN_STEPS:-1500}" \
bash "$TINYASR_TRAIN/finetune.sh" --partial-init --dry-run

echo ">> launching real run (Ctrl-C within 8s to abort)..."; sleep 8
EXP_DIR="$PWD/exp/finetune" INIT_CKPT="$INIT_CKPT" TOK_DIR="$TOK_DIR" \
MIX_JSON="$PWD/data/mix.json" DEV_CUTS="$PWD/data/valid.jsonl.gz" \
MODEL_LANGS=sw GPUS="${GPUS:-0}" \
START_STEP="${START_STEP:-1000}" END_STEP="${END_STEP:-6000}" \
COOLDOWN_STEPS="${COOLDOWN_STEPS:-1500}" \
bash "$TINYASR_TRAIN/finetune.sh" --partial-init

echo "[done] exp/finetune/checkpoint-*.pt"
