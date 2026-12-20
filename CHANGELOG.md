# Changelog

All notable changes to SafariGemma will be documented in this file.

The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

---

## [Unreleased]

### Added
- Initial repository bootstrap: Python package scaffold, CLI, Android starter (Medina), configs, docs, CI pipeline
- Core protocol definitions for translation, ASR, TTS, language identification engines
- Language registry (languages.yaml) covering English, Kinyarwanda, Kiswahili, isiZulu, Dholuo, Akan
- Model registry (models.yaml) with candidate models identified but not yet integrated
- Medina Android application skeleton — offline-first translation between English and Kinyarwanda
- Architecture decision records: offline-first (ADR-0001), Android-first (ADR-0002)
- `safari` CLI with `languages list`, `models list`, and `doctor` commands

### Status
- All African language capabilities: **planned** (no model inference yet)
- English bridging: **in progress**
- No models have been released or downloaded

---

## [0.1.0.dev0] — 2026-12-20

Initial development snapshot. Repository structure established. No production-ready capabilities.

[Unreleased]: https://github.com/ngesamarvine/safarigemma/compare/v0.1.0.dev0...HEAD
[0.1.0.dev0]: https://github.com/ngesamarvine/safarigemma/releases/tag/v0.1.0.dev0
