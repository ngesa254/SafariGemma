# AGENTS.md — Instructions for AI Coding Agents

This file provides guidance for AI coding agents (Claude Code, Copilot, Cursor, etc.) working
on the SafariGemma repository.

---

## Project Identity

- **Name:** SafariGemma / Safari Njema
- **Founder:** Ngesa N. Marvin
- **Purpose:** Offline-first multilingual AI for African languages
- **Status:** Early research. No models released. No production users.

Do NOT claim any organizational affiliation. This is an independent personal project.

---

## Critical Rules

### Never fabricate capabilities
- All African language features (Kinyarwanda, Kiswahili, isiZulu, Dholuo, Akan) are **planned**.
- Do not mark any language as "supported" or "working" unless a real model has been integrated
  and evaluated.
- Never return mock translations from real inference code paths without clear labeling.

### Stubs must fail loudly
Every stub implementation must raise a specific exception, not silently return fake data:
```python
# CORRECT
raise ModelNotFoundError("No model loaded for kin→eng. Download a language pack first.")

# WRONG
return "Muraho"  # fake translation returned silently
```

### Typed Python throughout
- All new Python code must have type annotations.
- Run `mypy --strict` before committing.
- Use `ruff` for formatting.

### License awareness
- MMS-TTS-kin (Meta) is CC BY-NC 4.0 — non-commercial only. Never use it in commercial paths.
- Always check `models.yaml` for the license field before integrating a model.
- Do not add model weights to git. Weights go on Hugging Face.

---

## Repository Layout

```
src/safarigemma/     — Python package (the ML pipeline + CLI)
configs/             — YAML config files (language registry, model registry, etc.)
apps/medina/android/ — Android application (Kotlin + Jetpack Compose)
training/            — Training scripts and configurations
evaluation/          — Evaluation scripts and benchmarks
research/            — Research notebooks and experiments
docs/                — Project documentation
tests/               — Python tests (unit, integration)
scripts/             — Utility scripts
models/              — Model manifests ONLY (no weights in git)
data/                — Data manifests, schemas, cards (no raw data in git)
```

---

## Python Package

The package is at `src/safarigemma/`. Entry point for the CLI is `safarigemma.cli:app`.

Key modules:
- `core/interfaces.py` — Protocol definitions. Implementations must satisfy these.
- `core/exceptions.py` — All custom exceptions. Use them.
- `core/types.py` — Typed dataclasses. Add fields here, not ad-hoc dicts.
- `inference/registry.py` — Model registry. Register new models here.
- `language_packs/manager.py` — Language pack download and management.

---

## Android App (Medina)

- Located at `apps/medina/android/`
- Kotlin + Jetpack Compose + Material3
- minSdk 26, targetSdk 34
- **Offline-first requirement:** All translation must work in airplane mode.
  Every new feature must pass the airplane mode test before merge.
- `inference/MockTranslationEngine.kt` is clearly labeled as a mock — do not remove the label.
- `inference/InferenceManager.kt` manages model loading state — it must surface errors clearly
  to the UI rather than silently returning empty strings.

---

## Configs

- `configs/languages.yaml` — Add languages here with accurate status fields.
- `configs/models.yaml` — Add candidate models here with license fields.
- Do not change `status: planned` to anything else without actual evidence.

---

## Commit Convention

Use Conventional Commits:
```
feat(translation): add Kinyarwanda tokenizer
fix(cli): handle missing config file gracefully
docs(adr): add ADR-0003 for quantization backend
test(evaluation): add BLEU unit tests
```

Do NOT add "Co-Authored-By: Claude" or any AI attribution to commit messages.

---

## Tests

- Tests live in `tests/unit/` and `tests/integration/`.
- Run `pytest tests/ -m "not slow"` for the fast suite.
- Slow tests (model downloads) are marked `@pytest.mark.slow` and skipped in CI.
- All tests must pass before opening a PR.

---

## What to Avoid

- Do not create a GitHub organization for this project.
- Do not claim Google, DeepMind, or any organizational affiliation.
- Do not modify branches other than `safarinjema-medina` without explicit instruction.
- Do not push to remote without being told.
- Do not add heavy ML dependencies (torch, transformers) to the base install — they belong
  in optional extras.
