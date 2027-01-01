// Drive a real headless Chrome over the DevTools protocol (no extra packages; Node >= 22 has WebSocket).
//   node scripts/site/browser_check.mjs shot <url> <out.png> [--mobile]
//   node scripts/site/browser_check.mjs transcribe <site_url> <audio.wav> [--control <hf_url> <sha256> <slot>]
// `transcribe` uses the real playground: upload -> Transcribe -> read the transcript (model from models.json,
// downloaded from Hugging Face). --control also runs the page's worker with a second, known-good model.
// Uses a throwaway profile. Set CHROME_PROXY (e.g. http://proxy.example:8080) on networks that need a proxy.
import { spawn } from "node:child_process";
import fs from "node:fs";
import os from "node:os";
import path from "node:path";

const CHROME = process.env.CHROME || "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome";
const [mode, url, arg3, ...rest] = process.argv.slice(2);
const PORT = 9300 + Math.floor(Math.random() * 500);
const profile = fs.mkdtempSync(path.join(os.tmpdir(), "sn-chrome-"));
const flags = [`--headless=new`, `--remote-debugging-port=${PORT}`, `--user-data-dir=${profile}`, "--no-first-run",
  "--no-default-browser-check", "--autoplay-policy=no-user-gesture-required"];
if (process.env.CHROME_PROXY) flags.push(`--proxy-server=${process.env.CHROME_PROXY}`, "--proxy-bypass-list=127.0.0.1;localhost");
const chrome = spawn(CHROME, [...flags, "about:blank"], { stdio: "ignore" });
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

async function connect() {
  for (let i = 0; i < 50; i++) {
    try { const r = await fetch(`http://127.0.0.1:${PORT}/json/new?about:blank`, { method: "PUT" }); if (r.ok) return (await r.json()).webSocketDebuggerUrl; } catch {}
    await sleep(200);
  }
  throw new Error("Chrome did not start");
}
const ws = new WebSocket(await connect());
await new Promise((r) => ws.addEventListener("open", r, { once: true }));
let seq = 0; const pending = new Map(), listeners = [];
ws.addEventListener("message", (ev) => {
  const m = JSON.parse(ev.data);
  if (m.id && pending.has(m.id)) { const { res, rej } = pending.get(m.id); pending.delete(m.id); m.error ? rej(new Error(m.error.message)) : res(m.result); }
  else listeners.forEach((f) => f(m));
});
const cdp = (method, params = {}) => new Promise((res, rej) => { const id = ++seq; pending.set(id, { res, rej }); ws.send(JSON.stringify({ id, method, params })); });
const evaluate = async (expr) => { const r = await cdp("Runtime.evaluate", { expression: expr, awaitPromise: true, returnByValue: true });
  if (r.exceptionDetails) throw new Error(r.exceptionDetails.exception?.description || r.exceptionDetails.text); return r.result.value; };
const logs = [];
listeners.push((m) => {
  if (m.method === "Runtime.exceptionThrown") logs.push("EXCEPTION " + (m.params.exceptionDetails.exception?.description || m.params.exceptionDetails.text));
  if (m.method === "Runtime.consoleAPICalled" && ["error", "warning"].includes(m.params.type)) logs.push(m.params.type.toUpperCase() + " " + m.params.args.map((a) => a.value ?? a.description).join(" "));
  if (m.method === "Log.entryAdded" && ["error", "warning"].includes(m.params.entry.level)) logs.push("LOG " + m.params.entry.text + (m.params.entry.url ? " " + m.params.entry.url : ""));
});
await cdp("Page.enable"); await cdp("Runtime.enable"); await cdp("Log.enable");
async function open(u, mobile) {
  await cdp("Emulation.setDeviceMetricsOverride", mobile ? { width: 390, height: 844, deviceScaleFactor: 2, mobile: true } : { width: 1280, height: 900, deviceScaleFactor: 1, mobile: false });
  const loaded = new Promise((r) => listeners.push((m) => m.method === "Page.loadEventFired" && r()));
  await cdp("Page.navigate", { url: u }); await loaded; await sleep(1500);
}

try {
  if (mode === "shot") {
    const mobile = rest.includes("--mobile");
    await open(url, mobile);
    const { cssContentSize: s } = await cdp("Page.getLayoutMetrics");
    const overflow = await evaluate("document.documentElement.scrollWidth - window.innerWidth");
    const shot = await cdp("Page.captureScreenshot", { format: "png", captureBeyondViewport: true, clip: { x: 0, y: 0, width: s.width, height: s.height, scale: 1 } });
    fs.writeFileSync(arg3, Buffer.from(shot.data, "base64"));
    console.log(`${arg3}: ${Math.round(s.width)}x${Math.round(s.height)} CSS px, horizontal overflow ${overflow}px`);
  } else if (mode === "transcribe") {
    const wav = path.resolve(arg3);
    await open(new URL("web/", url).href, false);
    await evaluate(`new Promise((r,j)=>{const t=Date.now();(function w(){const s=document.querySelector('#model');if(s&&!s.disabled&&s.options.length&&s.value)return r();if(Date.now()-t>15000)return j(new Error('model list did not load'));setTimeout(w,100)})()})`);
    const reg = await evaluate(`document.querySelector('#model').value`);
    const { root } = await cdp("DOM.getDocument");
    const { nodeId } = await cdp("DOM.querySelector", { nodeId: root.nodeId, selector: "#file" });
    await cdp("DOM.setFileInputFiles", { nodeId, files: [wav] });
    await evaluate(`new Promise((r,j)=>{const t=Date.now();(function w(){const b=document.querySelector('#transcribe');if(!b.disabled){b.click();return r()}if(Date.now()-t>10000)return j(new Error('Transcribe never enabled'));setTimeout(w,100)})()})`);
    const t0 = Date.now(); const seen = new Set();
    let status = "";
    while (Date.now() - t0 < 300000) {
      status = await evaluate(`document.querySelector('#status').textContent`);
      const key = status.replace(/[\d.]+ MB of/, "N MB of");
      if (!seen.has(key)) { seen.add(key); console.log("  status:", status); }
      if (/^Finished|Could not|failed|mismatch|No transcript|error/i.test(status)) break;
      await sleep(700);
    }
    const transcript = await evaluate(`document.querySelector('#transcript').textContent`);
    console.log(`PLAYGROUND (${reg}) -> ${transcript}`);
    if (rest[0] === "--control") {
      const [curl, csha, slot] = rest.slice(1);
      // run the page's own worker with a second model: same decode path as app.js (AudioContext + OfflineAudioContext)
      const { nodeId: n2 } = await cdp("DOM.querySelector", { nodeId: root.nodeId, selector: "body" });
      await evaluate(`(()=>{const i=document.createElement('input');i.type='file';i.id='__probe';document.body.append(i)})()`);
      const { root: r2 } = await cdp("DOM.getDocument");
      const { nodeId: pid } = await cdp("DOM.querySelector", { nodeId: r2.nodeId, selector: "#__probe" });
      await cdp("DOM.setFileInputFiles", { nodeId: pid, files: [wav] });
      const out = await evaluate(`(async()=>{
        const f=document.querySelector('#__probe').files[0];const ctx=new AudioContext();
        const d=await ctx.decodeAudioData(await f.arrayBuffer());const o=new OfflineAudioContext(1,Math.ceil(d.duration*16000),16000);
        const s=o.createBufferSource();s.buffer=d;s.connect(o.destination);s.start();const pcm=(await o.startRendering()).getChannelData(0).slice();await ctx.close();
        const reg=await (await fetch('../models.json')).json();const m=reg.models[0];const HF=(r,v,x)=>'https://huggingface.co/'+r+'/resolve/'+v+'/'+encodeURIComponent(x);
        const w=new Worker('./asr-worker.js');
        return await new Promise((res)=>{w.onmessage=({data})=>{if(data.type==='result'||data.type==='error'){w.terminate();res(data)}};
          w.postMessage({type:'transcribe',pcm:pcm.buffer,model:{id:'control',url:${JSON.stringify(curl)},sha256:${JSON.stringify(csha)},language:${JSON.stringify(slot)}},
            vad:{url:HF(m.hf_repo,m.revision,m.vad_file),sha256:m.vad_sha256}},[pcm.buffer]);});})()`);
      console.log(`CONTROL  (${slot}) -> ${out.text || out.type + ": " + out.text}`);
      if (out.runtime) console.log(`  runtime ${out.runtime}, ${(out.seconds / out.elapsed).toFixed(1)}x real time in Chrome`);
    }
  }
  if (logs.length) { console.log("browser console:"); [...new Set(logs)].slice(0, 15).forEach((l) => console.log("  " + l)); }
  else console.log("browser console: no errors or warnings");
} catch (e) {
  console.error("FAILED:", e.message); if (logs.length) console.error(logs.join("\n")); process.exitCode = 1;
} finally {
  ws.close(); const exited = new Promise((r) => chrome.once("exit", r)); chrome.kill();
  await Promise.race([exited, sleep(3000)]);
  try { fs.rmSync(profile, { recursive: true, force: true, maxRetries: 10, retryDelay: 200 }); } catch { /* temp dir; the OS cleans it */ }
}
