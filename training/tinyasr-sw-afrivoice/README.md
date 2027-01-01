# TinyASR Swahili × Afrivoice — training runbook

Train the **first TinyASR (Zapformer) Swahili pack on DigitalUmuganda/Afrivoice_Swahili**
and ship it to your Hugging Face. Nobody has done this combination yet (others used
NeMo / Whisper / w2v-bert on Afrivoice; Lapkei used FLEURS+CommonVoice+ALFFA for
TinyASR). See `../../docs/ECOSYSTEM.md`.

> **Update 2027-01-01 — Lapkei's FP32 is no longer required.** almugabo's working
> recipe (`../../kinyarwanda_asr_ft/models/TinyASR-Kinyarwanda-v1/`, shared with us)
> fine-tunes a **stock Telegram float32 pack** (`ro-sq`, `sq` slot, stock tokenizer)
> straight to a new language: stock ≈100% WER → **8.1% DU / 24.8% CV** on Kinyarwanda.
> The proven path for Swahili is to mirror that recipe (stock pack + Afrivoice), reusing
> his pinned deps (`torch 2.5.1+cu124`, `k2 1.24.4.dev20250208+cuda12.4.torch2.5.1`,
> `icefall @ b7d623a`, `lhotse 2.0.1`), his `env.sh`, and his **icefall/tinyasr
> patches** (which this pipeline does not yet apply). Note `--use-bf16` is not a
> trainer flag; precision lives in the recipe JSON. `REQUEST_TO_LAPKEI.md` is now
> optional (only for continuing Lapkei's own Swahili weights).

**Strategy (original, superseded by the note above):** continue-fine-tune the
existing `lapkeilabs/tinyasr-sw` Zapformer on Afrivoice, keeping its tokenizer.
Start from its `.tzf` (dequantized to training layout), add ~3,100h of Afrivoice,
re-QAT, re-export.

```
sw.tzf.gz ──dequantize──> float32 ──finetune(+Afrivoice)──> avg ──QAT──> new .tzf.gz ──push──> HF
```

---

## Pipeline

| Step | Script | Where it runs | Output |
|---|---|---|---|
| 0 | `make env` | GPU box | k2/icefall/tinyasr-train deps |
| 1 | `01_download_data.py` | CPU, big disk | `data/raw/*.wav` + `train.jsonl` / `valid.jsonl` |
| 2 | `02_prepare_cuts.sh` | CPU | `data/train.jsonl.gz`, `data/valid.jsonl.gz`, `data/mix.json` |
| 3 | `03_dequantize.sh` | CPU/GPU | `exp/float_init/` (training-layout checkpoint) |
| 4 | `04_finetune.sh` | **GPU** | `exp/finetune/checkpoint-*.pt` |
| 5 | `05_qat_export.sh` | **GPU** | `exports/tinyasr-sw-afrivoice.tzf.gz` |
| 6 | `06_evaluate.py` | CPU | `eval_results/*.json` (Lapkei-style WER/CER) |
| 7 | `07_push_to_hub.py` | CPU | model on `$HF_REPO` |

One-shot on Modal (A100): `python modal_train.py` runs steps 2–6 on cloud GPU.

---

## Prerequisites / the real blockers

1. **k2 + icefall (the finicky part).** Must match your CUDA + PyTorch exactly.
   Defaults here target **A100, CUDA 12.1, PyTorch 2.4**. See `requirements.txt`
   and `make env`. For **Huawei Ascend / NPU**, k2 has no official build — use the
   Modal/NVIDIA path, or raise it as a separate port.
2. **Gated dataset.** Afrivoice_Swahili is `gated: auto` + CC-BY-4.0. Accept terms
   once in the browser with the HF account behind `$HF_TOKEN`
   (https://huggingface.co/datasets/DigitalUmuganda/Afrivoice_Swahili). ~268 GB —
   need ~350 GB free disk. `01_download_data.py` streams to avoid a full snapshot.
3. **Dequantize round-trip is unproven.** Lapkei shipped only the INT4 `.tzf`
   (no float32). Step 3 expands it with `dequantize.py --training-layout`; step 4
   uses `--partial-init`. **Inspect the loaded/missing-tensor report before a long
   run** — if it looks wrong, fall back to training a fresh tokenizer + init from a
   related Telegram float32 pack.
4. **Domain mismatch.** Afrivoice is image-prompted descriptions (ag/edu/finance/
   gov/health), not travel conversation. Mix in FLEURS/CommonVoice replay
   (`MIX_JSON` weights) so Medina's conversational use isn't crowded out.

---

## Quick start

```bash
cp .env.example .env            # fill HF_TOKEN + HF_REPO
make env                        # install deps (GPU box)
make data                       # step 1  (accept dataset terms first!)
make cuts                       # step 2
make dequant                    # step 3  — CHECK the tensor report
make finetune                   # step 4  (GPU, hours)
make export                     # step 5  (GPU)
make eval                       # step 6
make push                       # step 7  -> your HF repo
```

Everything writes under `data/`, `exp/`, `exports/`, `eval_results/` — all
git-ignored (see `.gitignore`). Model weights never go in git.

## Attribution (required before shipping)

Your model card **must** credit: DigitalUmuganda (Afrivoice, CC-BY-4.0),
lapkeilabs/tinyasr-sw (base pack), TelegramMessenger/TinyASR (architecture +
toolkit, Apache-2.0), Silero VAD (MIT). Template in `MODEL_CARD_TEMPLATE.md`.
Ship as Apache-2.0.
