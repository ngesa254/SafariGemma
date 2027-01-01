---
license: apache-2.0
language:
- sw
- en
library_name: tinyasr
tags:
- tinyasr
- tinyasr_zapformer_tdt
- automatic-speech-recognition
- speech-to-text
- swahili
- kiswahili
- streaming
- int4
- edge-ai
- on-device
datasets:
- DigitalUmuganda/Afrivoice_Swahili
base_model: lapkeilabs/tinyasr-sw
base_model_relation: finetune
model-index:
- name: tinyasr-sw-afrivoice
  results:
  - task: {type: automatic-speech-recognition, name: Speech recognition}
    dataset: {type: DigitalUmuganda/Afrivoice_Swahili, name: Afrivoice Swahili (held-out)}
    metrics:
    - {type: wer, value: TODO, name: WER (normalized, %)}
    - {type: cer, value: TODO, name: CER (normalized, %)}
---

# TinyASR-SW-Afrivoice

A tiny (~34 MiB, INT4) **Swahili** speech-recognition pack for the
[TinyASR](https://github.com/dkaraush/tinyasr) engine — runs **offline on CPU**
and in the browser (WASM) / on mobile. Built for
[SafariGemma / Medina](https://github.com/<you>/SafariGemma), an offline-first
multilingual communication app.

This is the **first TinyASR/Zapformer Swahili model trained on
DigitalUmuganda/Afrivoice_Swahili** (~3,100 h). It continues the
`lapkeilabs/tinyasr-sw` Zapformer with Afrivoice domain data (agriculture,
education, finance, government, health), then re-quantizes (INT4 group-64 QAT).

## Results

| Test set | Clips | WER norm | CER norm | WER raw |
|---|---|---|---|---|
| Afrivoice held-out | TODO | **TODO** | TODO | TODO |
| FLEURS sw_ke | TODO | TODO | TODO | TODO |
| Common Voice sw | TODO | TODO | TODO | TODO |

*(Fill from `eval_results/`. For Bantu languages CER tracks human perception
better than WER.)*

## Usage

```bash
pip install --only-binary=:all: tinyasr
hf download <you>/tinyasr-sw-afrivoice tinyasr-sw-afrivoice.tzf.gz silero_vad.onnx.gz --local-dir m
```

```python
from tinyasr import Model
model = Model("m/tinyasr-sw-afrivoice.tzf.gz", vad="m/silero_vad.onnx.gz",
              offline=True, threads=4)
print(model.transcribe("audio.mp3", language="sw").text)
```

## Training

Continue-fine-tune of `lapkeilabs/tinyasr-sw` on Afrivoice using the official
TinyASR toolkit (`TelegramMessenger/TinyASR` → `train/`): dequantize → finetune
(`--partial-init`, Afrivoice + general-domain replay) → checkpoint-average →
INT4 group-64 QAT → `.tzf.gz`. Pipeline:
`SafariGemma/training/tinyasr-sw-afrivoice/`.

## Attribution & licenses

- **Dataset:** DigitalUmuganda/Afrivoice_Swahili — **CC-BY-4.0** (© Digital Umuganda).
- **Base model:** lapkeilabs/tinyasr-sw — Apache-2.0.
- **Architecture + toolkit:** TelegramMessenger/TinyASR — Apache-2.0.
- **VAD:** Silero VAD — MIT.

This model is released under **Apache-2.0**. If you use it, please cite Digital
Umuganda (Afrivoice), Lapkei Labs, and Telegram's TinyASR.

## Limitations

Afrivoice is image-prompted, domain-descriptive speech — strongest on clean,
single-speaker audio in the five covered domains. Spontaneous conversational and
heavy code-switched speech may degrade. Not evaluated for medical/legal use.
