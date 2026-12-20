# Contributing to SafariGemma

Thank you for your interest in contributing. SafariGemma is an early-stage research project
focused on offline-first AI for African languages. Contributions that advance language coverage,
model quality, or accessibility are especially welcome.

---

## Ways to Contribute

### Language expertise
If you are a native or proficient speaker of any target language (Kinyarwanda, Kiswahili,
isiZulu, Dholuo, Akan varieties), your linguistic expertise is invaluable:
- Review translations and flag errors
- Contribute to test sets and evaluation data
- Help define text normalization rules

### Code
- Python (ML pipeline, CLI, evaluation)
- Kotlin/Jetpack Compose (Medina Android app)
- Android/LiteRT on-device inference

### Research
- Dataset discovery and curation notes
- Benchmark design for low-resource African languages
- Architecture experiments (quantization, distillation)

### Documentation
- Improving clarity
- Translating docs into target languages

---

## Getting Started

1. **Fork and clone** the repository.
2. **Install development dependencies:**
   ```bash
   uv sync --extra dev
   ```
3. **Verify your environment:**
   ```bash
   safari doctor
   ```
4. **Run tests** to confirm everything passes:
   ```bash
   pytest tests/ -m "not slow"
   ```

---

## Development Workflow

1. Create a branch from `main` with a descriptive name:
   ```
   feat/kinyarwanda-tokenizer
   fix/cli-doctor-output
   docs/adr-tts-backend
   ```
2. Make your changes with typed Python throughout.
3. Stubs must raise `NotImplementedError` or `ModelNotFoundError` with a clear message — never silently return fake data.
4. Add or update tests.
5. Run the full check suite:
   ```bash
   make lint typecheck test
   ```
6. Open a pull request against `main` using the PR template.

---

## Code Standards

- Python 3.11+, fully typed.
- `ruff` for linting and formatting (enforced by pre-commit).
- `mypy --strict` for type checking.
- No hard dependencies on CUDA, internet access, or paid APIs in the base install.
- Never present mock output as real model inference — label it clearly.

---

## Commit Messages

Use [Conventional Commits](https://www.conventionalcommits.org/):

```
feat(translation): add Kinyarwanda tokenizer stub
fix(cli): correct language list ordering
docs(adr): add ADR-0003 for quantization strategy
test(evaluation): add BLEU unit tests
```

---

## Data and Model Ethics

- Do not contribute datasets without clear provenance and license.
- Do not contribute model weights without confirming the upstream license allows redistribution.
- MMS-TTS-kin (Meta) is non-commercial — do not include it in any commercial context.
- When in doubt, open an issue to discuss before contributing.

---

## Code of Conduct

All contributors must follow our [Code of Conduct](CODE_OF_CONDUCT.md).

---

## Questions?

Open an issue or start a discussion. The project is maintained by Ngesa N. Marvin
(marvinngesa@gmail.com).
