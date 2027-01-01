// Real end-to-end check of site/web/asr-worker.js: real tinyasr.wasm, real models, real audio, in Node's
// WebAssembly engine (same APIs a browser worker uses). Hugging Face URLs from site/models.json are served from
// local copies of the same files; checksums are verified by the worker exactly as in the browser.
//
// usage: node scripts/site/run_worker_real.mjs <clips.json> <dir with model files>
//   clips.json: [{id, pcm: <path to 16 kHz mono float32le>, ref}]
//   model dir: TinyASR-Swahili-SafariNjema-E1.tzf.gz, silero_vad.onnx.gz, and optional control models
import fs from "node:fs";
import path from "node:path";
import vm from "node:vm";
import crypto from "node:crypto";
import { fileURLToPath } from "node:url";

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "../..");
const SITE = path.join(ROOT, "site");
const [clipsPath, modelDir] = process.argv.slice(2);
const registry = JSON.parse(fs.readFileSync(path.join(SITE, "models.json"), "utf8"));

// ---------- browser-worker environment ----------
const messages = [];
const fetched = [];
let tamper = null;                                   // file name whose bytes get corrupted (checksum test)
globalThis.self = globalThis;
self.location = { href: "http://site.local/web/asr-worker.js" };
self.postMessage = (m) => messages.push(m);
globalThis.fetch = async (url) => {
  const u = new URL(String(url));
  let file;
  if (u.hostname === "huggingface.co") file = path.join(modelDir, decodeURIComponent(u.pathname.split("/").pop()));
  else file = path.join(SITE, u.pathname);
  fetched.push(u.hostname === "huggingface.co" ? "HF:" + path.basename(file) : u.pathname);
  if (!fs.existsSync(file)) return new Response("not found", { status: 404 });
  let buf = fs.readFileSync(file);
  if (tamper && path.basename(file) === tamper) { buf = Buffer.from(buf); buf[buf.length - 20] ^= 0xff; }
  return new Response(buf, { headers: { "content-length": String(buf.length) } });
};
const store = new Map();                             // minimal Cache Storage (Node has none)
globalThis.caches = { open: async () => ({
  match: async (k) => (store.has(k) ? new Response(store.get(k)) : undefined),
  put: async (k, r) => { store.set(k, Buffer.from(await r.arrayBuffer())); },
  delete: async (k) => store.delete(k),
}) };
vm.runInThisContext(fs.readFileSync(path.join(SITE, "web/asr-worker.js"), "utf8"), { filename: "asr-worker.js" });

// ---------- helpers ----------
const HF = (repo, rev, file) => `https://huggingface.co/${repo}/resolve/${rev}/${encodeURIComponent(file)}`;
const sha = (f) => crypto.createHash("sha256").update(fs.readFileSync(f)).digest("hex");
const specOf = (m) => ({ model: { id: m.id, url: HF(m.hf_repo, m.revision, m.model_file), sha256: m.model_sha256, bytes: m.model_bytes, language: m.language_slot },
                         vad: { url: HF(m.hf_repo, m.revision, m.vad_file), sha256: m.vad_sha256, bytes: m.vad_bytes } });
const control = (id, file, lang) => ({ model: { id, url: HF("control/x", "r", file), sha256: sha(path.join(modelDir, file)), language: lang },
                                      vad: specOf(registry.models[0]).vad });
const norm = (t) => t.normalize("NFKC").replace(/\[[^\]]*\]/g, " ").toLowerCase().replace(/[^\p{L}\p{N}'\s]/gu, " ").replace(/\s+/g, " ").trim();
function ed(a, b) { const d = Array.from({ length: a.length + 1 }, (_, i) => [i, ...Array(b.length).fill(0)]);
  for (let j = 1; j <= b.length; j++) d[0][j] = j;
  for (let i = 1; i <= a.length; i++) for (let j = 1; j <= b.length; j++) d[i][j] = Math.min(d[i-1][j] + 1, d[i][j-1] + 1, d[i-1][j-1] + (a[i-1] === b[j-1] ? 0 : 1));
  return d[a.length][b.length]; }
const clips = JSON.parse(fs.readFileSync(clipsPath, "utf8"));
async function run(spec, label, subset = clips) {
  let errs = 0, words = 0, audio = 0, el = 0, res; const statuses = [];
  for (const c of subset) {
    messages.length = 0;
    const b = fs.readFileSync(c.pcm), pcm = new Float32Array(b.buffer.slice(b.byteOffset, b.byteOffset + b.byteLength));
    await self.onmessage({ data: { type: "transcribe", pcm: pcm.buffer, ...spec } });
    statuses.push(...messages.filter((m) => m.type === "status").map((m) => m.text));
    const err = messages.find((m) => m.type === "error");
    if (err) return { error: err.text, statuses };
    res = messages.find((m) => m.type === "result");
    const r = norm(c.ref).split(" "), h = norm(res.text) ? norm(res.text).split(" ") : [];
    errs += ed(r, h); words += r.length; audio += res.seconds; el += res.elapsed;
  }
  const out = { label, wer: +(100 * errs / words).toFixed(1), x: +(audio / el).toFixed(1), runtime: res.runtime, model: res.model,
                sample: res.text.slice(0, 90), statuses };
  console.log(`${label.padEnd(44)} WER ${String(out.wer).padStart(5)}%  ${String(out.x).padStart(5)}x RT  model=${out.model}  runtime=${out.runtime}`);
  return out;
}

// ---------- scenario ----------
let fail = 0;
const check = (ok, what) => { console.log(`  ${ok ? "PASS" : "FAIL"}  ${what}`); if (!ok) fail++; };
const e1 = registry.models.find((m) => m.id === registry.default);

console.log(`registry default: ${e1.id} (${e1.hf_repo}@${e1.revision.slice(0, 7)})\n`);
const a = await run(specOf(e1), `1. ${e1.id} from models.json, first load`);
check(a.runtime === "tinyasr-relaxed.wasm", "relaxed-SIMD build selected when the engine validates it");
check(a.statuses.some((s) => s.startsWith("Downloading model")), "download progress reported");
check(store.size === 2, "model + VAD stored in Cache Storage after verification");

const haveLap = fs.existsSync(path.join(modelDir, "control_lapkei_sw.tzf.gz"));
if (haveLap) {
  const b = await run(control("lapkei-sw", "control_lapkei_sw.tzf.gz", "sw"), "2. switch to control: lapkeilabs/tinyasr-sw (sw)");
  check(b.model === "lapkei-sw" && b.wer < 30, `version switch frees the old model and loads the new one (WER ${b.wer}%)`);
}
if (fs.existsSync(path.join(modelDir, "control_stock_ro-sq.tzf.gz")))
  await run(control("stock-ro-sq", "control_stock_ro-sq.tzf.gz", "sq"), "2b. control: untouched TinyASR ro-sq (sq)");
fetched.length = 0;
const c = await run(specOf(e1), `3. back to ${e1.id} (should come from cache)`, clips.slice(0, 1));
check(!fetched.some((f) => f.startsWith("HF:")), "second load of a version makes no network request (Cache Storage hit)");
check(c.statuses.some((s) => s.includes("saved on this device")), "user is told the model came from the device");

store.clear(); tamper = e1.model_file;
messages.length = 0;
await self.onmessage({ data: { type: "transcribe", pcm: new Float32Array(16000).buffer, model: { ...specOf(e1).model, id: "tampered" }, vad: specOf(e1).vad } });
const bad = messages.find((m) => m.type === "error");
check(bad && /checksum mismatch/.test(bad.text), `corrupted download refused: "${bad?.text}"`);
check(!store.has(specOf(e1).model.url), "corrupted bytes are not cached");
tamper = null;
console.log(fail ? `\n${fail} CHECK(S) FAILED` : "\nALL REAL-RUNTIME CHECKS PASSED");
process.exitCode = fail ? 1 : 0;
