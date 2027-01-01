#!/usr/bin/env bash
# Step 5 — average cooldown checkpoints, run INT4 group-64 QAT, export .tzf.gz.
set -euo pipefail
HERE=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
cd "$HERE"
set -a; [ -f .env ] && . ./.env; set +a
TINYASR_TRAIN=${TINYASR_TRAIN:-../../tinyasr-train/train}
TOK_DIR="$PWD/exp/float_init/tokenizer"
mkdir -p exports

EXP_DIR="$PWD/exp/finetune" QAT_DIR="$PWD/exp/qat" \
TOK_DIR="$TOK_DIR" MIX_JSON="$PWD/data/mix.json" \
DEV_CUTS="$PWD/data/valid.jsonl.gz" MODEL_LANGS=sw GPUS="${GPUS:-0}" \
SOUP_CKPTS="${SOUP_CKPTS:-4500,5000,5500,6000}" QAT_STEPS="${QAT_STEPS:-1500}" \
OUT_TZF="$PWD/exports/tinyasr-sw-afrivoice.tzf.gz" \
bash "$TINYASR_TRAIN/qat_and_export.sh"

echo "[done] exports/tinyasr-sw-afrivoice.tzf.gz"
ls -lh exports/tinyasr-sw-afrivoice.tzf.gz
