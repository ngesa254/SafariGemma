// Structural checks for site/ before publishing (run in CI and locally): node scripts/site/validate_site.mjs
import fs from "node:fs";
import path from "node:path";
import crypto from "node:crypto";
import { execFileSync } from "node:child_process";
import { fileURLToPath } from "node:url";

const SITE = process.env.SITE_DIR || path.resolve(path.dirname(fileURLToPath(import.meta.url)), "../../site");
let errors = 0, warnings = 0;
const err = (m) => { console.log("  ERROR  " + m); errors++; };
const warn = (m) => { console.log("  WARN   " + m); warnings++; };
const ok = (m) => console.log("  ok     " + m);
const read = (p) => fs.readFileSync(path.join(SITE, p), "utf8");
const json = (p) => { try { return JSON.parse(read(p)); } catch (e) { err(`${p}: ${e.message}`); return null; } };
const hex = (s, n) => typeof s === "string" && new RegExp(`^[0-9a-f]{${n}}$`).test(s);

console.log("models.json (version registry)");
const reg = json("models.json");
if (reg) {
  const ids = new Set();
  if (!Array.isArray(reg.models) || !reg.models.length) err("models must be a non-empty array");
  for (const m of reg.models || []) {
    for (const k of ["id", "name", "status", "summary", "hf_repo", "revision", "model_file", "model_sha256", "vad_file", "vad_sha256", "language_slot"])
      if (!m[k]) err(`${m.id || "?"}: missing ${k}`);
    if (ids.has(m.id)) err(`duplicate id ${m.id}`); ids.add(m.id);
    if (!hex(m.revision, 40)) err(`${m.id}: revision must be a full 40-character commit hash (pinned, immutable)`);
    if (!hex(m.model_sha256, 64) || !hex(m.vad_sha256, 64)) err(`${m.id}: sha256 values must be 64 hex characters`);
    if (!/^[\w.-]+\/[\w.-]+$/.test(m.hf_repo || "")) err(`${m.id}: hf_repo must be owner/name`);
  }
  if (!ids.has(reg.default)) err(`default "${reg.default}" is not a listed model`);
  if (!errors) ok(`${reg.models.length} version(s), default ${reg.default}`);
}

console.log("data/benchmarks.json (preliminary measurements)");
const bench = json("data/benchmarks.json");
if (bench && reg) {
  const known = new Set([...reg.models.map((m) => m.id), ...Object.keys(bench.references || {})]);
  for (const g of bench.groups || []) {
    if (!["accuracy", "functional", "speed"].includes(g.kind)) err(`${g.id}: unknown kind ${g.kind}`);
    if (!g.conditions) err(`${g.id}: every group must state its conditions`);
    for (const r of g.rows || []) {
      if (!known.has(r.model)) err(`${g.id}: unknown model "${r.model}" (add it to models.json or references)`);
      if (g.kind !== "speed" && r.evaluated !== false && !(r.wer_norm >= 0)) err(`${g.id}/${r.model}: wer_norm missing (or mark evaluated:false with a note)`);
      if (r.wer_norm > 1.5) warn(`${g.id}/${r.model}: wer_norm ${r.wer_norm} looks like a percentage; use a fraction (0.058 = 5.8%)`);
    }
  }
  ok(`${(bench.groups || []).length} group(s)`);
}

console.log("benchmark-data.json (accuracy matrix)");
const matrix = json("benchmark-data.json");
if (matrix) {
  const mids = new Set(matrix.models.map((m) => m.id));
  for (const r of matrix.rows) for (const [id, s] of Object.entries(r.scores || {})) {
    if (!mids.has(id)) err(`${r.id}: score for unknown model ${id}`);
    if ((s.wer != null || s.cer != null) && (!s.source || !(r.clips > 0) || /pending/i.test(r.protocol))) err(`${r.id}/${id}: scored cells need source, clips and protocol`);
    for (const k of ["wer", "cer"]) if (s[k] != null && s[k] <= 1.5 && s[k] > 0) warn(`${r.id}/${id}: ${k} ${s[k]} looks like a fraction; the matrix uses percentages`);
  }
  const html = read("benchmark.html"), m = html.match(/const initial=(\{.*?\});\n/s);
  if (!m) warn("benchmark.html: embedded fallback data not found");
  else if (JSON.stringify(JSON.parse(m[1])) !== JSON.stringify(matrix)) warn("benchmark.html's embedded fallback differs from benchmark-data.json (the page shows the JSON once loaded; update both to keep the offline view current)");
  else ok("embedded fallback matches benchmark-data.json");
  ok(`${matrix.models.length} models x ${matrix.rows.length} rows`);
}

console.log("runtime provenance");
const prov = json("web/runtime/PROVENANCE.json");
for (const [name, f] of Object.entries(prov?.files || {})) {
  const h = crypto.createHash("sha256").update(fs.readFileSync(path.join(SITE, "web/runtime", name))).digest("hex");
  h === f.sha256 ? ok(`${name} matches dkaraush/tinyasr@${prov.commit.slice(0, 7)}`) : err(`${name}: sha256 ${h} != PROVENANCE ${f.sha256}`);
}

console.log("links and scripts");
const pages = ["index.html", "benchmark.html", "models.html", "research.html", "web/index.html"];
for (const p of pages) {
  const html = read(p);
  for (const [, ref] of html.matchAll(/(?:href|src)="([^"]+)"/g)) {
    if (/^(https?:|mailto:|data:|#|blob:)/.test(ref)) continue;
    const target = path.join(SITE, path.dirname(p), ref.split(/[?#]/)[0]);
    const exists = fs.existsSync(target) && (fs.statSync(target).isFile() || fs.existsSync(path.join(target, "index.html")));
    if (!exists) err(`${p}: broken link ${ref}`);
  }
}
for (const js of ["web/app.js", "web/asr-worker.js", "assets/prelim.js"]) {
  try { execFileSync(process.execPath, ["--check", path.join(SITE, js)], { stdio: "pipe" }); } catch (e) { err(`${js}: ${String(e.stderr).split("\n").slice(0, 3).join(" ")}`); }
}
ok(`${pages.length} pages checked`);

console.log(errors ? `\n${errors} error(s), ${warnings} warning(s)` : `\nSITE OK (${warnings} warning(s))`);
process.exitCode = errors ? 1 : 0;
