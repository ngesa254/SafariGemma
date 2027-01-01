/* Contract test for site/web/asr-worker.js with a mock runtime (fast, no model). The real-runtime check is
   scripts/site/run_worker_real.mjs; the real-browser check is scripts/site/browser_check.mjs. */
const assert = require('node:assert/strict'), fs = require('node:fs'), vm = require('node:vm'), path = require('node:path');
const crypto = require('node:crypto'), { gzipSync } = require('node:zlib');
const script = fs.readFileSync(path.join(__dirname, '../../site/web/asr-worker.js'), 'utf8');
const sha = b => crypto.createHash('sha256').update(b).digest('hex');
const MODEL_A = gzipSync(Buffer.from('model-a')), MODEL_B = gzipSync(Buffer.from('model-b')), VAD = gzipSync(Buffer.from('vad'));
const spec = (id, bytes, language = 'sq') => ({
  model: { id, url: `https://huggingface.co/x/resolve/r/${id}.tzf.gz`, sha256: sha(bytes), language },
  vad: { url: 'https://huggingface.co/x/resolve/r/silero_vad.onnx.gz', sha256: sha(VAD) }
});

function makeContext({ relaxedValid = true } = {}) {
  const messages = [], memory = { buffer: new ArrayBuffer(2 * 1024 * 1024) };
  let cursor = 2048, pending = [], loads = 0, frees = 0, lastLanguage, nextModel = 100;
  const fetched = [];
  const enc = new TextEncoder(), dec = new TextDecoder();
  const writeStr = (t, p) => new Uint8Array(memory.buffer).set(enc.encode(t + '\0'), p);
  const readStr = p => { const d = new Uint8Array(memory.buffer); let e = p; while (d[e]) e++; return dec.decode(d.subarray(p, e)); };
  const api = { memory,
    tinyasr_alloc(n) { const p = cursor; cursor += Math.ceil(n / 8) * 8; assert(cursor < memory.buffer.byteLength); return p; },
    tinyasr_dealloc() {}, tinyasr_load() { loads++; return nextModel++; }, tinyasr_free() { frees++; },
    tinyasr_file_new(m, lang) { assert(m >= 100); lastLanguage = readStr(lang); return 6; },
    tinyasr_file_push(_f, p, n) { assert(n <= 80000); assert.equal(new Float32Array(memory.buffer, p, n)[0], .25); pending.push([{ text: 'Habari' }, { text: 'za' }, { text: 'leo' }]); },
    tinyasr_file_next() { if (!pending.length) return 0; writeStr(JSON.stringify(pending.shift()), 128); return 128; },
    tinyasr_file_finish() {}, tinyasr_file_free() {} };
  const self = { location: { href: 'http://localhost:8080/web/asr-worker.js' }, postMessage(m) { messages.push(m); } };
  const body = u => u.pathname.endsWith('/model-a.tzf.gz') || u.pathname.endsWith('/A.tzf.gz') ? MODEL_A
    : u.pathname.endsWith('/B.tzf.gz') ? MODEL_B : u.pathname.endsWith('silero_vad.onnx.gz') ? VAD
    : u.pathname.endsWith('tinyasr-relaxed.wasm') ? Buffer.from('relaxed') : Buffer.from('plain');
  const context = { self, URL, TextDecoder, TextEncoder, Uint8Array, Float32Array, ArrayBuffer, JSON, Math, Number, String, Promise,
    performance, DecompressionStream, Response, Blob, crypto: globalThis.crypto,
    fetch: async u => { u = new URL(String(u)); fetched.push(u.pathname.split('/').pop()); return new Response(body(u)); },
    WebAssembly: { validate: b => relaxedValid || Buffer.from(b).toString() !== 'relaxed', instantiate: async () => ({ instance: { exports: api } }) } };
  vm.createContext(context); vm.runInContext(script, context);
  return { self, messages, fetched, get loads() { return loads; }, get frees() { return frees; }, get lastLanguage() { return lastLanguage; } };
}
const pcm = () => new Float32Array(16000).fill(.25).buffer;
const last = (c, type) => [...c.messages].reverse().find(m => m.type === type);

(async () => {
  const a = makeContext();
  await a.self.onmessage({ data: { type: 'transcribe', pcm: pcm(), ...spec('A', MODEL_A) } });
  const r1 = last(a, 'result');
  assert.equal(r1.text, 'Habari za leo'); assert.equal(r1.seconds, 1); assert.equal(r1.model, 'A');
  assert.equal(r1.runtime, 'tinyasr-relaxed.wasm'); assert.equal(a.lastLanguage, 'sq'); assert.equal(a.loads, 1);

  await a.self.onmessage({ data: { type: 'transcribe', pcm: pcm(), ...spec('A', MODEL_A) } });
  assert.equal(a.loads, 1, 'same version must reuse the loaded model');

  await a.self.onmessage({ data: { type: 'transcribe', pcm: pcm(), ...spec('B', MODEL_B, 'sw') } });
  assert.equal(a.loads, 2); assert.equal(a.frees, 1, 'switching version frees the previous model');
  assert.equal(last(a, 'result').model, 'B'); assert.equal(a.lastLanguage, 'sw');

  const bad = spec('C', MODEL_A); bad.model.url = bad.model.url.replace('C.tzf.gz', 'B.tzf.gz');  // bytes of B, hash of A
  await a.self.onmessage({ data: { type: 'transcribe', pcm: pcm(), ...bad } });
  assert.match(last(a, 'error').text, /checksum mismatch/); assert.equal(a.loads, 2, 'a mismatched model is never loaded');

  await a.self.onmessage({ data: { type: 'transcribe', pcm: new ArrayBuffer(0), ...spec('A', MODEL_A) } });
  assert.match(last(a, 'error').text, /10 minutes/);
  await a.self.onmessage({ data: { type: 'transcribe', pcm: pcm() } });
  assert.match(last(a, 'error').text, /No model version/);

  const b = makeContext({ relaxedValid: false });
  await b.self.onmessage({ data: { type: 'transcribe', pcm: pcm(), ...spec('A', MODEL_A) } });
  assert.equal(last(b, 'result').runtime, 'tinyasr.wasm', 'falls back to the plain build');

  console.log('PASS: per-request model spec, relaxed -> plain fallback, SHA-256 refusal, reuse, version switch + free, input errors.');
})().catch(e => { console.error(e); process.exitCode = 1; });
