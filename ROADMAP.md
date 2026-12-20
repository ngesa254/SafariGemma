# SafariGemma Roadmap

This roadmap describes 8 research and development phases. Timelines are aspirational —
this is a research project, not a product. All milestones may shift based on findings.

---

## Phase 1 — Foundation (Current)

**Goal:** Establish the research infrastructure and project identity.

- [x] Repository structure, Python package scaffold
- [x] Language registry (6 languages)
- [x] Model registry with candidate architectures
- [x] CLI (`safari`) with doctor, language list, model list
- [x] Medina Android app skeleton (offline-first architecture)
- [x] Core protocol definitions (TranslationEngine, ASR, TTS, LangID)
- [ ] Pre-commit hooks, CI pipeline
- [ ] Developer documentation

---

## Phase 2 — Data & Baselines

**Goal:** Establish data foundations for English ↔ Kinyarwanda.

- [ ] Audit existing parallel corpora (JW300, FLORES-200, CCAligned, local sources)
- [ ] Establish evaluation benchmarks (FLORES-200 devtest as primary)
- [ ] Data pipeline scripts for cleaning and formatting
- [ ] Text normalization for Kinyarwanda (phoneme rules, diacritics)
- [ ] Language identification baseline
- [ ] Common Voice Kinyarwanda ASR baseline evaluation

---

## Phase 3 — Translation Engine

**Goal:** Working English ↔ Kinyarwanda translation (may be online-assisted at first).

- [ ] Evaluate AfriqueGemma-4B on Kinyarwanda translation
- [ ] Evaluate NLLB-200-distilled-600M as baseline
- [ ] Fine-tune on domain-relevant parallel data (conversational, travel)
- [ ] Implement TranslationEngine with real model backend
- [ ] Quantization evaluation (INT8 / INT4) for on-device feasibility

---

## Phase 4 — On-Device Inference

**Goal:** Complete offline inference on a mid-range Android device.

- [ ] Convert translation model to LiteRT (TFLite) or llama.cpp format
- [ ] Implement InferenceManager in Android (Medina)
- [ ] Benchmark: latency < 2s for 50-token sentence on Pixel 6a equivalent
- [ ] Memory footprint < 1 GB model + runtime
- [ ] Airplane mode test suite: all translation features pass with no network
- [ ] Language pack download and verification

---

## Phase 5 — Speech

**Goal:** Add ASR and TTS in Kinyarwanda for voice-first translation.

- [ ] Evaluate MMS-ASR for Kinyarwanda (note: CC BY-NC 4.0)
- [ ] Evaluate omniASR-LLM-300M on Kinyarwanda
- [ ] MMS-TTS-kin integration (note: non-commercial license — label clearly)
- [ ] VAD (Voice Activity Detection) for push-to-talk
- [ ] End-to-end speech pipeline: speak → translate → speak
- [ ] Integrate ASR + TTS into Medina Android app

---

## Phase 6 — Language Expansion

**Goal:** Extend to Kiswahili, then isiZulu and Dholuo.

- [ ] Kiswahili translation (leverage Gemma-2-Swahili community work)
- [ ] Kiswahili ASR and TTS
- [ ] Kiswahili in Medina app
- [ ] isiZulu translation baseline
- [ ] Dholuo translation baseline
- [ ] Akan (Asante Twi) baseline with Masakhane collaboration

---

## Phase 7 — Evaluation Framework

**Goal:** Establish honest, reproducible benchmarks.

- [ ] FLORES-200 evaluation suite for all supported pairs
- [ ] Human evaluation protocol with native speaker reviewers
- [ ] Publish evaluation results (even unflattering ones)
- [ ] WER/CER benchmarks for ASR
- [ ] MOS (Mean Opinion Score) protocol for TTS
- [ ] Comparison with existing systems (documented methodology)

---

## Phase 8 — Open Release

**Goal:** Release models, datasets, and apps under clear licenses.

- [ ] Model cards for all released models
- [ ] Dataset cards for all used datasets
- [ ] Model weights on Hugging Face (where license permits)
- [ ] Medina on Google Play (or F-Droid)
- [ ] Research paper submission
- [ ] Community governance structure

---

## What This Roadmap Is Not

- This is not a product launch timeline.
- No African language capability will be marked as "ready" until it passes human evaluation.
- The timeline depends entirely on funding, compute, and community support.
- Phases may overlap or reorder based on findings.
