/* SafariNjema adapter for the single-thread TinyASR WebAssembly C API.
 * Upstream API: https://github.com/dkaraush/tinyasr/blob/main/src/ffi.rs (runtime: Apache-2.0, runtime/LICENSE-TINYASR-RUNTIME).
 *
 * The page sends {type:'transcribe', pcm, model:{id,url,sha256,bytes,language}, vad:{url,sha256,bytes}}.
 * Models come from pinned Hugging Face revisions (immutable URLs), are checked against their SHA-256,
 * kept in the browser's Cache Storage after the first download, gunzipped here, and loaded once per version.
 * The recognition loop is the one verified against the real runtime (see scripts/site/run_worker_real.mjs).
 */
const base = new URL('./runtime/', self.location.href);
const WASM = ['tinyasr-relaxed.wasm', 'tinyasr.wasm'];  // relaxed SIMD where the browser has it: faster; float results may differ very slightly
const CACHE = 'safarinjema-models-v1';
const BEAM = 4;                                           // the library default; 1 is greedy and ~20% faster in wasm
let api, model = 0, modelId = null, wasmName = null;
let busy = false;
const send = (type, extra = {}) => self.postMessage({type, ...extra});
function bytes() { return new Uint8Array(api.memory.buffer); }
function cString(ptr) {
  if (!ptr) return '';
  const mem = bytes(); let end = ptr;
  while (end < mem.length && mem[end] !== 0) end++;
  return new TextDecoder().decode(mem.subarray(ptr, end));
}
function alloc(n) {
  const p = api.tinyasr_alloc(n);
  if (!p) throw new Error('WebAssembly memory allocation failed.');
  return p;
}
function put(input) {
  const a = input instanceof Uint8Array ? input : new Uint8Array(input);
  const p = alloc(a.byteLength);
  bytes().set(a, p);
  return {p, n: a.byteLength};
}
function free(a) { if (a?.p) api.tinyasr_dealloc(a.p, a.n); }
const mb = n => (n / 1e6).toFixed(1) + ' MB';

async function openCache() {
  try { return typeof caches !== 'undefined' ? await caches.open(CACHE) : null; } catch { return null; }
}
/* Fetch a pinned asset: from Cache Storage if present, else the network (with progress), then verify SHA-256. */
async function fetchPinned(url, sha256, label, expected) {
  const cache = await openCache();
  let buf = null, fromCache = false;
  if (cache) {
    try { const hit = await cache.match(url); if (hit) { buf = await hit.arrayBuffer(); fromCache = true; } } catch { buf = null; }
  }
  if (!buf) {
    const r = await fetch(url, {mode: 'cors'});
    if (!r.ok) throw new Error(`${label}: download failed (HTTP ${r.status}).`);
    const total = Number(r.headers.get('content-length')) || expected || 0;
    if (r.body && total) {
      const reader = r.body.getReader(), parts = []; let got = 0, last = 0;
      for (;;) {
        const {done, value} = await reader.read();
        if (done) break;
        parts.push(value); got += value.byteLength;
        if (got - last > 512 * 1024 || got === total) { last = got; send('status', {text: `Downloading ${label}… ${mb(got)} of ${mb(total)}`}); }
      }
      const out = new Uint8Array(got); let o = 0;
      for (const p of parts) { out.set(p, o); o += p.byteLength; }
      buf = out.buffer;
    } else {
      buf = await r.arrayBuffer();
    }
  }
  if (sha256 && typeof crypto !== 'undefined' && crypto.subtle) {
    const hex = [...new Uint8Array(await crypto.subtle.digest('SHA-256', buf))].map(b => b.toString(16).padStart(2, '0')).join('');
    if (hex !== sha256) {
      if (fromCache && cache) await cache.delete(url);
      throw new Error(`${label}: checksum mismatch, refusing to load it. Reload to download it again.`);
    }
  }
  if (cache && !fromCache) { try { await cache.put(url, new Response(buf.slice(0))); } catch { /* storage full or denied: still works */ } }
  return {buf, fromCache};
}
async function gunzip(buf) {
  if (typeof DecompressionStream === 'undefined') throw new Error('This browser cannot unpack gzip. Update Chrome, Edge, Safari or Firefox.');
  return new Response(new Blob([buf]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer();
}
async function loadRuntime() {
  if (api) return;
  send('status', {text: 'Loading the TinyASR WebAssembly runtime…'});
  let bin = null;
  for (const name of WASM) {
    try {
      const r = await fetch(new URL(name, base));
      if (!r.ok) continue;
      const b = await r.arrayBuffer();
      if (WebAssembly.validate(b)) { bin = b; wasmName = name; break; }
    } catch { /* try the next build */ }
  }
  if (!bin) throw new Error('The TinyASR runtime could not be loaded in this browser (WebAssembly SIMD is required).');
  const module = await WebAssembly.instantiate(bin, {env: {now: () => performance.now() / 1000}});
  api = module.instance.exports;
  const funcs = ['tinyasr_alloc', 'tinyasr_dealloc', 'tinyasr_load', 'tinyasr_free', 'tinyasr_file_new', 'tinyasr_file_push', 'tinyasr_file_next', 'tinyasr_file_finish', 'tinyasr_file_free'];
  if (!api.memory || funcs.some(n => typeof api[n] !== 'function')) { api = null; throw new Error('The runtime uses an incompatible TinyASR ABI.'); }
}
async function initialize(spec) {
  await loadRuntime();
  if (model && modelId === spec.model.id) return;
  const label = spec.model.id;
  const [w, v] = await Promise.all([
    fetchPinned(spec.model.url, spec.model.sha256, `model ${label}`, spec.model.bytes),
    fetchPinned(spec.vad.url, spec.vad.sha256, 'voice-activity model', spec.vad.bytes)
  ]);
  send('status', {text: `Unpacking model ${label}${w.fromCache ? ' (saved on this device)' : ''}…`});
  const [weights, vad] = await Promise.all([gunzip(w.buf), gunzip(v.buf)]);
  if (model) { api.tinyasr_free(model); model = 0; modelId = null; }
  let a, vv, e;
  try {
    a = put(weights); vv = put(vad); e = put(new Uint8Array(1024));
    model = api.tinyasr_load(a.p, a.n, vv.p, vv.n, e.p, e.n);
    if (!model) throw new Error(cString(e.p) || 'Model failed to load. Verify model and runtime versions.');
    modelId = spec.model.id;
  } finally { free(a); free(vv); free(e); }
  send('status', {text: `Model ${label} loaded (${wasmName}). Transcribing locally…`});
}
function textOf(words) {
  return words.map((w, i) => (i && !w.join && !/^\n/.test(w.text) ? ' ' : '') + w.text).join('');
}
function recognize(pcm, language) {
  let l, e, f, chunkPtr;
  const words = [];
  const started = performance.now();
  const chunkSize = 80000;
  try {
    l = put(new TextEncoder().encode(language + '\0')); e = put(new Uint8Array(1024));
    f = api.tinyasr_file_new(model, l.p, BEAM, e.p, e.n);
    if (!f) throw new Error(cString(e.p) || 'Could not initialize Kiswahili recognition.');
    chunkPtr = alloc(chunkSize * 4);
    const drain = () => {
      for (;;) {
        const ptr = api.tinyasr_file_next(f);
        if (!ptr) break;
        const value = JSON.parse(cString(ptr));
        if (!Array.isArray(value)) throw new Error('Unexpected TinyASR result format.');
        words.push(...value);
        send('partial', {text: textOf(words)});
      }
    };
    for (let off = 0; off < pcm.length; off += chunkSize) {
      const part = pcm.subarray(off, off + chunkSize);
      new Float32Array(api.memory.buffer, chunkPtr, part.length).set(part);
      api.tinyasr_file_push(f, chunkPtr, part.length);
      drain();
      send('progress', {value: Math.min(.99, (off + part.length) / pcm.length)});
    }
    api.tinyasr_file_finish(f); drain();
    return {text: textOf(words).trim(), words, seconds: pcm.length / 16000, elapsed: (performance.now() - started) / 1000, model: modelId, runtime: wasmName};
  } finally {
    if (f) api.tinyasr_file_free(f);
    if (chunkPtr) api.tinyasr_dealloc(chunkPtr, chunkSize * 4);
    free(l); free(e);
  }
}
self.onmessage = async ({data}) => {
  if (data.type !== 'transcribe') return;
  if (busy) { send('error', {text: 'A transcription is already running.'}); return; }
  busy = true;
  try {
    if (!data.model?.url || !data.vad?.url || !data.model?.language) throw new Error('No model version selected.');
    const pcm = new Float32Array(data.pcm);
    if (!pcm.length || pcm.length > 16000 * 600) throw new Error('Choose audio between 0 and 10 minutes.');
    await initialize(data);
    send('result', recognize(pcm, data.model.language));
  } catch (err) { send('error', {text: err.message || String(err)}); }
  finally { busy = false; }
};
