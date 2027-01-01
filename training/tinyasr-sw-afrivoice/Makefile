## TinyASR Swahili × Afrivoice — orchestration.
## Reads .env; each target wraps one pipeline step. See README.md.

SHELL := /bin/bash
-include .env
export

TINYASR_TRAIN ?= ../../tinyasr-train/train
GPUS ?= 0
DATA := data
EXP  := exp
EXPORTS := exports
EVAL := eval_results

.PHONY: help env data cuts dequant finetune export eval push clean all

help:
	@echo "Targets: env data cuts dequant finetune export eval push | all | clean"
	@echo "Edit .env first (HF_TOKEN, HF_REPO, MAX_HOURS, ...)."

## Step 0 — deps. See requirements.txt header for the exact torch/k2/icefall pins.
env:
	pip install torch==2.4.1 torchaudio==2.4.1 --index-url https://download.pytorch.org/whl/cu121
	pip install k2 -f https://k2-fsa.github.io/k2/cuda.html || \
		(echo ">> pick the k2 build matching torch 2.4.1+cu121 from the page"; exit 1)
	[ -d icefall ] || git clone https://github.com/k2-fsa/icefall.git
	pip install -e icefall --no-deps
	pip install -r requirements.txt
	@echo ">> verify: python -c 'import torch,k2,lhotse;print(torch.__version__,k2.__version__)'"

## Step 1 — download gated Afrivoice, resample to 16k mono, write JSONL.
data:
	python 01_download_data.py --dataset "$(DATASET)" --out-dir "$(DATA)" \
		--max-hours "$(MAX_HOURS)" --valid-hours 2

## Step 2 — JSONL -> Lhotse cuts + mixture file (with optional replay weight).
cuts:
	bash 02_prepare_cuts.sh

## Step 3 — expand the base .tzf into a float32 training checkpoint.
dequant:
	bash 03_dequantize.sh
	@echo ">> INSPECT exp/float_init/ and the dequantize log before finetuning."

## Step 4 — continue fine-tune on Afrivoice (GPU).
finetune:
	bash 04_finetune.sh

## Step 5 — average + QAT + export .tzf.gz (GPU).
export:
	bash 05_qat_export.sh

## Step 6 — WER/CER eval -> Lapkei-style JSON.
eval:
	python 06_evaluate.py --tzf "$(EXPORTS)/tinyasr-sw-afrivoice.tzf.gz" \
		--out-dir "$(EVAL)"

## Step 7 — push pack + card to your HF repo.
push:
	python 07_push_to_hub.py --repo "$(HF_REPO)" \
		--tzf "$(EXPORTS)/tinyasr-sw-afrivoice.tzf.gz" --eval-dir "$(EVAL)"

all: data cuts dequant finetune export eval push

clean:
	rm -rf "$(EXP)" "$(EXPORTS)" "$(EVAL)"
	@echo ">> left $(DATA)/ in place (large download). rm -rf data to drop it."
