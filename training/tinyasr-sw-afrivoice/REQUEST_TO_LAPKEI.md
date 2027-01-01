# Request to Lapkei Labs — tinyasr-sw FP32 base + tokenizer

**Who:** Lapkei Labs (`lapkeilabs` on HF) = the lab behind `tinyasr-sw`,
`whisper-kalenjin-v3-turbo`, `swahili-kalenjin-mt-lora`, etc. Public contact:
Tony Kipkemboi (tonykipkemboi.com, X/GitHub/LinkedIn). Reach via an HF
Discussion on `lapkeilabs/tinyasr-sw`, or directly.

**Why:** `lapkeilabs/tinyasr-sw` ships only the INT4 `sw.tzf.gz`. To *continue-
fine-tune* it on DigitalUmuganda/Afrivoice_Swahili (for SafariGemma / Medina,
Apache-2.0, on-device, offline) we need the pre-quantization artifacts — a
dequantized INT4 start loses precision and lacks the SentencePiece tokenizer the
trainer requires.

## The ask (ideal)

The original training-master artifacts for tinyasr-sw v1:

- `model.safetensors` — **float32** master checkpoint (pre-QAT, ideally the
  checkpoint-averaged FP32 before INT4 group-64 QAT)
- `tokenizer/` — the exact SentencePiece dir (`tokenizer.model` + `.vocab`,
  `own.json` / language ordering)
- `tokens.json`
- `config.json` (training recipe / `zapformer_c6`-style args) + which base pack
  it was initialized from
- confirm: vocab size (config says 1024), language ordering (`["sw","en"]`),
  embedding + joiner output dims

## Fallback if FP32 is unavailable

At minimum the **SentencePiece tokenizer dir + tokens.json**. With those we can
dequantize `sw.tzf.gz` to a training-layout FP32 (`dequantize.py
--training-layout`) and continue with `--partial-init`, accepting the precision
hit. Without the tokenizer we cannot tokenize new transcripts consistently with
the model's embedding/output token IDs.

## Offer back

We'll publish the Afrivoice-adapted pack Apache-2.0 with full attribution to
Lapkei (base), DigitalUmuganda (data, CC-BY-4.0), and Telegram (architecture),
and share eval (FLEURS / Common Voice / Afrivoice, + the original tinyasr-sw as
the E0 baseline) so improvements are reproducible. Happy to collaborate on
Kenyan Swahili / code-switch / Sheng data quality with Digital Umuganda.
