#!/usr/bin/env bash
# Step 2 — JSONL -> Lhotse cut manifests + mixture file.
# Optionally blends in general-domain replay (FLEURS/CommonVoice) to stop the
# narrow Afrivoice domain from crowding out conversational Swahili.
set -euo pipefail
HERE=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
cd "$HERE"
set -a; [ -f .env ] && . ./.env; set +a
TINYASR_TRAIN=${TINYASR_TRAIN:-../../tinyasr-train/train}
REPLAY_WEIGHT=${REPLAY_WEIGHT:-0.2}
mkdir -p data

python3 "$TINYASR_TRAIN/prepare_cuts.py" --input data/train.jsonl --lang sw \
  --out-cuts data/train.jsonl.gz --out-mix data/mix.json
python3 "$TINYASR_TRAIN/prepare_cuts.py" --input data/valid.jsonl --lang sw \
  --out-cuts data/valid.jsonl.gz

# Optional replay: if data/replay.jsonl exists (your FLEURS/CommonVoice sw dump),
# add it to the mixture with weight REPLAY_WEIGHT. prepare_cuts writes mix.json as
# {abs_cut_path: weight}; we append the replay cuts and renormalize.
if [ -f data/replay.jsonl ]; then
  python3 "$TINYASR_TRAIN/prepare_cuts.py" --input data/replay.jsonl --lang sw \
    --out-cuts data/replay.jsonl.gz
  python3 - "$REPLAY_WEIGHT" <<'PY'
import json, sys, os
w = float(sys.argv[1])
mix = json.load(open("data/mix.json"))
# scale existing (Afrivoice) to (1-w), add replay at w
tot = sum(mix.values()) or 1.0
mix = {k: (1-w)*v/tot for k, v in mix.items()}
mix[os.path.abspath("data/replay.jsonl.gz")] = w
json.dump(mix, open("data/mix.json", "w"), indent=2)
print("mixture:", mix)
PY
fi
echo "[done] data/train.jsonl.gz, data/valid.jsonl.gz, data/mix.json"
