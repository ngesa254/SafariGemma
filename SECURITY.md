# Security Policy

## Supported Versions

SafariGemma is in early research development (pre-alpha). No production versions have been released.

| Version       | Supported |
|---------------|-----------|
| 0.1.0.dev0    | Research only — not for production use |

## Scope

This project is a research codebase. The primary security concern at this stage is:

- **Dependency vulnerabilities** in the Python package and Android app.
- **Model supply chain** — model weights loaded from Hugging Face must be verified against published hashes.
- **Data handling** — conversation data stored locally (Room DB) on Android must not be exfiltrated.

## Reporting a Vulnerability

If you discover a security vulnerability in SafariGemma, please do **not** open a public GitHub issue.

Report privately to: **marvinngesa@gmail.com**

Include:
- Description of the vulnerability
- Steps to reproduce
- Potential impact
- Suggested fix (if any)

You will receive a response within 72 hours. We will work with you to understand and address the
issue before any public disclosure.

## Model Security

- Model weights are **not** bundled in this repository.
- When downloading weights from Hugging Face, always verify SHA-256 hashes against published manifests.
- Do not load model weights from untrusted sources — on-device inference with tampered weights
  could produce harmful outputs.

## Android App Security

- Medina stores conversation history locally using Room DB. This data never leaves the device
  by design (offline-first architecture).
- No analytics, telemetry, or crash reporting is sent to any server.
- Microphone access is used only for speech input and is not recorded or transmitted.
