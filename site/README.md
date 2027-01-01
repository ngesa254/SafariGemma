# SafariNjema site (GitHub Pages)

Published from this folder by `.github/workflows/pages.yml` to
`https://ngesa254.github.io/SafariGemma/` once Pages is enabled (Settings → Pages → Source: **GitHub Actions**)
and the folder is on `main`.

| URL | File | What it is |
|---|---|---|
| `/` | `index.html` | Home |
| `/web/` | `web/` | Speech playground: Kiswahili transcription in the browser (TinyASR WebAssembly) |
| `/benchmark.html` | `benchmark.html` | Accuracy matrix (official test sets) + preliminary measurements |
| `/models.html` | `models.html` | Model catalog |
| `/research.html` | `research.html` | Experiment timeline and evaluation protocol |

## How the playground works

- Runtime: `web/runtime/tinyasr-relaxed.wasm` (used where the browser supports relaxed SIMD: faster) or
  `tinyasr.wasm`, unmodified single-thread builds from dkaraush/tinyasr `39021c5` (see `PROVENANCE.json`,
  Apache-2.0 licence alongside).
- Models are **not** stored here. Each version is downloaded from its **pinned Hugging Face revision** (HF allows
  these cross-origin downloads), checked against its SHA-256, kept in the browser's Cache Storage so it downloads
  only once per device, unpacked and run in a Web Worker. Audio never leaves the device.
- The version picker lists every entry in `models.json`.

Verified on 2027-01-02: real Chrome, real upload, E1 downloaded from Hugging Face, transcribed at 19× real time
(`scripts/site/browser_check.mjs`); the same worker with a known-good Swahili model returns a correct transcript.

## Publishing a new model version (E2, E3, …)

1. Upload the model to Hugging Face (the notebook's release cell does this) and note the **commit hash** of that
   upload, the file names and the SHA-256 of the `.tzf.gz` and VAD files (the notebook prints them).
2. Add an entry to `models.json` (copy E1's block): `id`, `name`, `status`, `summary`, `hf_repo`, full 40-character
   `revision`, `model_file`, `model_sha256`, `model_bytes`, `vad_file`, `vad_sha256`, `vad_bytes`,
   `language_slot` (`sq` for packs trained in the ro-sq `sq` slot), `parameters`, `quantization`. Set `default`
   to the new id when it should be the one visitors get.
3. Publish its official test-set scores into the matrix:
   `python3 scripts/site/add_results.py --model e2 --results <PROJ>/results/sw_pilot_int4 --source <evidence URL>`
   (it refuses rows whose clip count or protocol does not match, as the dashboard requires).
4. Update `index.html` / `models.html` text for the release (these pages are static).
5. Check, then push to `main`:
   `node scripts/site/validate_site.mjs && node scripts/site/worker.test.cjs && node scripts/site/benchmark.test.cjs`

## Data files

- `models.json`: model versions served by the playground (the registry).
- `benchmark-data.json`: the accuracy matrix (official test sets only; percentages; every score with a source).
  `benchmark.html` embeds a copy as its instant first render; `add_results.py` updates both.
- `data/benchmarks.json`: preliminary measurements (dev samples, functional checks, speed), each group with its
  exact conditions and caveat. Fractions (0.058 = 5.8%).

## Preview locally

```sh
cd site && python3 -m http.server 8080    # then open http://localhost:8080/
```

Checks: `scripts/site/validate_site.mjs` (structure), `worker.test.cjs` (worker contract, mock runtime),
`benchmark.test.cjs` (dashboard), `run_worker_real.mjs` (real WASM + real models + real audio, in Node),
`browser_check.mjs` (real headless Chrome: screenshots and playground transcription; set `CHROME_PROXY` behind a
proxy).

## Credits

TinyASR runtime and base model: Telegram (dkaraush/tinyasr, Apache-2.0). Data: Digital Umuganda, Afrivoice
Swahili (CC BY 4.0). VAD: Silero (MIT). Site design:
original, inspired by Rwandan Imigongo patterns.
