#!/usr/bin/env bash
# Step 3 — expand the base INT4 .tzf into a float32 TRAINING-layout checkpoint.
# Lapkei shipped only sw.tzf.gz (no float32), so we reconstruct one to fine-tune.
# CRITICAL: read the tensor report this prints — if layers look wrong/missing,
# don't continue; fall back to a fresh tokenizer + a related Telegram float32 pack.
set -euo pipefail
HERE=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
cd "$HERE"
set -a; [ -f .env ] && . ./.env; set +a
TINYASR_TRAIN=${TINYASR_TRAIN:-../../tinyasr-train/train}
BASE_REPO=${BASE_REPO:-lapkeilabs/tinyasr-sw}
BASE_TZF=${BASE_TZF:-sw.tzf.gz}

mkdir -p exp
# Prefer the already-cloned local copy; else pull via hf.
LOCAL_TZF="../../tinyasr-sw/${BASE_TZF}"
if [ -f "$LOCAL_TZF" ]; then
  SRC="$LOCAL_TZF"
else
  hf download "$BASE_REPO" "$BASE_TZF" --local-dir exp/base
  SRC="exp/base/${BASE_TZF}"
fi

python3 "$TINYASR_TRAIN/dequantize.py" "$SRC" \
  --output-dir exp/float_init --training-layout

echo "[done] exp/float_init/  (model.(safetensors|pt) + tokenizer/)"
echo ">> REVIEW the loaded/missing-tensor report above before step 4."
