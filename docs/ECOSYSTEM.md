# SafariGemma Ecosystem Map

> A reference map of the open models, datasets, training toolkits, people, and
> methodology that SafariGemma / Medina builds on. Compiled from hands-on
> inspection of the repos cloned into this tree (see table below). All assets are
> Apache-2.0, MIT, or CC-BY unless noted — i.e. usable for a shippable,
> commercial offline app.

## The one-line thesis

Every component Medina needs (ASR, TTS, translation LLM, full voice-agent UX) now
has a **working, open, African-built reference** — mostly by two regional groups
(**Mbaza NLP / almugabo** for Kinyarwanda, **Msingi AI / Lapkei Labs** for
Swahili). The gap is no longer *"does it exist"* but *"make it run offline,
on-device, with no signal."* That constraint is SafariGemma's differentiator.

---

## 1. What's in this tree

| Path | What it is | Modality | License | Role for Medina |
|---|---|---|---|---|
| `tinyasr/` | Telegram's tinyasr **Rust inference engine** (dkaraush fork) + prebuilt INT4 `.tzf` packs (75 langs) | ASR runtime | Apache-2.0 | On-device ASR engine (CPU/WASM) |
| `tinyasr-train/train/` | **Official training toolkit** (from `TelegramMessenger/TinyASR`): Zapformer-v10 + Zipformer-v9a arch, QAT, exporters | ASR training | Apache-2.0 | Fine-tune / train new language packs |
| `tinyasr-sw/` | **lapkeilabs/tinyasr-sw** — Swahili + Kenyan-English code-switch pack | ASR model | Apache-2.0 | Swahili ASR, drop-in |
| `TinyASR-Kinyarwanda-v1/` | **almugabo** Kinyarwanda pack + **float32 checkpoint** | ASR model | Apache-2.0 | Kinyarwanda ASR (MVP), re-trainable |
| `kinyarwanda_asr/` | almugabo's catalog + scripts of every Kinyarwanda ASR effort (NeMo, KinSpeak, OmniASR) | ASR recipes | — | Reference / recipe |
| `kinyarwanda_ft_llm/` | almugabo's staged LLM pipeline: CPT → MT instruct → general instruct → vocab reduction | LLM training | — | Translation-brain recipe |
| `grants_dataset/` | almugabo's research-funding dataset tooling | data (non-AI) | — | Tangential (author's other work) |
| `voicera-africa/` | **Africa-Voice-AI** full Swahili voice-agent platform (ASR→LLM→TTS streaming + telephony) | voice-agent app | see repo | **UX reference** (cloud/GPU, not on-device) |
| `Sauti/` | **Msingi-AI** Swahili TTS fine-tune (XTTS v2 on Google Waxal) | TTS training | see repo | TTS candidate |
| `msingi1/` | **Msingi-AI** small-scale Swahili foundation LLM | LLM | MIT | Swahili translation-brain candidate |
| `rlhf-book/` | Nathan Lambert (Ai2) — RLHF / post-training theory | reference | see repo | Post-training theory for the Gemma leg |
| `africa-tts/` | sibling TTS project (pre-existing in tree) | TTS | see repo | TTS candidate |

---

## 2. The three legs of Medina, by language

| Leg | Kinyarwanda (Mbaza NLP / almugabo) | Swahili (Msingi AI / Lapkei) |
|---|---|---|
| **ASR** | `TinyASR-Kinyarwanda-v1` (8.1% WER Digital Umuganda / 24.8% CommonVoice) | `lapkeilabs/tinyasr-sw` (18% avg WER, beats Whisper-v3), `msingiai/sauti-asr` |
| **TTS** | *(gap)* | `Sauti` (XTTS v2 / VoxCPM, CER 0.007) |
| **Translate / LLM** | `gemma3-141m-kinyarwanda-cpt-v1`, `gemma-4-E2B-kinyarwanda-asr`, `kinyarwanda_ft_llm` | `msingi1` |
| **Full app pattern** | — | `voicera-africa` (streaming + Africa's Talking telephony) |

**On-device vs cloud — the decisive line:** `voicera-africa` proves the voice-agent
UX (barge-in, streamed per-sentence TTS, pipelined ASR→LLM→TTS) but runs on
**Modal GPUs**. Medina's job is to deliver the *same loop* on tinyasr (CPU/WASM) +
a quantized Gemma, offline. Study voicera's `WEB_AGENT_API.md` for the flow; do
not copy its deployment model.

---

## 3. ASR verdict (supersedes the earlier MMS/omniASR comparison)

tinyasr is **no longer blocked on African-language coverage** — the community
produced Apache-2.0 Swahili and Kinyarwanda packs that beat Whisper-large-v3 and
MMS on East African speech at ~34 MiB. This **obsoletes MMS-ASR (CC BY-NC, not
commercial) and omniASR (unverified kin)** for the MVP.

- **Swahili:** use `tinyasr-sw` as-is.
- **Kinyarwanda:** use `TinyASR-Kinyarwanda-v1` as-is; fine-tune on travel/
  conversational domain later.
- **isiZulu / Dholuo / Kalenjin:** replicate the fine-tune recipe (below) from
  Telegram float32 checkpoints — *not* Whisper+LoRA (see Tony Kipkemboi, §6).

Benchmark lesson worth hard-coding into Phase-7 eval: for agglutinative Bantu
languages, **CER tracks human perception better than WER**; **beam search can beat
any training-recipe change** (Kipkemboi got +16 WER pts from beam=5 alone).

---

## 4. How to train / fine-tune a tinyasr pack

Toolkit lives in `tinyasr-train/train/`. The inference repo (`tinyasr/`) has
**no** training code — it's Rust runtime only.

**Two architectures:** Zapformer-v10 c6 (newer packs, `recipes/zapformer_c6.json`)
and Zipformer+TDT (earlier, `recipes/zipformer_tdt.json`). Check a pack's
`config.json` for which it uses. The Kinyarwanda pack = fine-tuned `ro-sq`
Zipformer; `tinyasr-sw` = Zapformer-v10.

**Hardware:** Linux + NVIDIA CUDA GPU, PyTorch/torchaudio/k2 + upstream
`k2-fsa/icefall`. **Not a laptop job** — run on Modal / GPUaaS cluster.

**Recipe (from `tinyasr-train/train/README.md`):**
1. **Data** — mono 16 kHz, JSONL `{"audio","text","id"}` (keep caps+punct) →
   `prepare_cuts.py` → Lhotse cuts + mixture/weights file. Add general-domain
   replay when adapting to a narrow domain; keep eval clips out.
2. **Tokenizer** — fine-tune = keep the pack's existing tokenizer + lang order;
   new lang = `train_tokenizer.py --size 1024`.
3. **Fine-tune** — `finetune.sh` with `INIT_CKPT=checkpoints/float32/<lang>/model.safetensors`
   (`--partial-init` for `*.dequantized.safetensors`; `dequantize.py --training-layout`
   to expand a `.tzf.gz`). Always `--dry-run` first.
4. **Average** — `checkpoint.py` over 3–5 cooldown-tail checkpoints ("model soup").
5. **QAT + export** — `qat_and_export.sh` → INT4 group-64 QAT → `.tzf.gz`
   (Zipformer uses `support/export_tzf2.py`).
6. **Validate** streaming + full-context vs baseline, then drop `.tzf.gz` into
   `tinyasr/models/`.

Worked example on disk: `TinyASR-Kinyarwanda-v1/checkpoints/float32/` is exactly
what `INIT_CKPT` points at.

**The proven end-to-end recipe (2027-01-01):** almugabo shared
`github.com/almugabo/kinyarwanda_asr_ft` (cloned to `kinyarwanda_asr_ft/`). Its
`models/TinyASR-Kinyarwanda-v1/` folder is the working pipeline behind the
released pack: `setup_vendor.sh` (icefall @ `b7d623a` + TinyASR rev `0b8ad96`, both
**patched**), `env.sh` (k2 library paths), `train_pilot.sh` → `run_full.sh`
(pilot 7k → full 18k → 3-pass 55k steps; average → QAT 1.5k → `export.sh --int4`),
and `results/` covering every stage from the stock `ro-sq` baseline (≈100% WER) to
8.1% DU / 24.8% CV. Key fact: he started from a **stock Telegram float32 pack**,
so a new language does **not** need the original author's FP32. Mirror this for
Swahili. The companion `kinyarwanda_llm_ft/` is the Gemma CPT recipe
(vocab 262k→64k + English replay).

---

## 5. Datasets

| Dataset | Lang | Size | License | Note |
|---|---|---|---|---|
| `DigitalUmuganda/Afrivoice_Swahili` | sw_KE | ~3,100 hrs / 561k clips / 268 GB | CC-BY-4.0 | 5 domains; **train your own Swahili pack** |
| `almugabo/kinyarwanda_asr_clean_v1` | rw | 1,390 hrs / 503k items | — | Source for Kinyarwanda pack |
| `almugabo/kinyarwanda-cpt-v1` | rw | 372k items | — | Continued-pretraining text |
| `google/WaxalNLP` (`swa_tts`) | sw | — | — | Used by `Sauti` TTS |
| FLEURS / Common Voice 17 / ALFFA | multi | — | CC | tinyasr eval sets |
| YODAS v3 (ESPnet) | multi | — | CC BY 3.0 | tinyasr base training corpus |

---

## 6. People & methodology

- **A. Lievin Mugabushaka (`almugabo`)** — Mbaza NLP (Rwanda). Built the entire
  Kinyarwanda stack: ASR, Gemma-based ASR, CPT LLM, datasets, and public
  fine-tuning pipelines. Closest existing analogue to Medina-for-Kinyarwanda.
- **Tony Kipkemboi** — ex-CrewAI/Snowflake/Bloomberg. Fine-tuned Whisper for
  **Kalenjin** ($24 LoRA, ~65% WER) and built **Rekody** (Rust+Tauri terminal
  dictation). His writeup is the cautionary tale: Whisper+LoRA lands far worse
  (~65% WER) than tinyasr fine-tunes (8–18%). Key lessons: beam search > training
  tweaks; CER > WER for Bantu; shard ordering silently encodes dialect bias.
- **Msingi AI / Lapkei Labs** — Kenyan groups behind Sauti (ASR/TTS), msingi1
  (LLM), and the Swahili ASR leaderboard.
- **Nathan Lambert (Ai2)** — `rlhf-book`, the open reference for post-training
  (instruction tuning, DPO/PPO, data curation). Informs the **Gemma translation
  leg**, not the speech models.
- **HF `context-course`** (Ben Burtenshaw, Vaibhav Srivastav) — agent-driven ML
  methodology (SKILLS.md/MCP/subagents/hooks; pretraining, inference-opt via
  llama.cpp/GGUF, dataset building). The training ground for the agent-driven
  workflow used by the Gemma speed challenge and for shipping Medina's models.

---

## 7. Open threads

- [ ] Wire `.tzf` packs into `src/safarigemma/speech/asr.py` via the `tinyasr`
      Python package (update its stale docstring that still lists MMS/omniASR/Whisper).
- [ ] Decide Swahili TTS: `Sauti` (XTTS/VoxCPM) vs `africa-tts` vs MMS-TTS.
- [ ] Decide translation brain: almugabo Gemma-Kinyarwanda vs `msingi1` vs
      fine-tuned AfriqueGemma.
- [ ] Join `gemma-challenge` (needs a new fine-grained token scoped to that org +
      job.write + HF Jobs billing — current `terminal-f` token is TechXOrigin-scoped).
- [ ] isiZulu / Dholuo packs: source data, then run the §4 recipe on GPUaaS.
