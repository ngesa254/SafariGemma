/* SafariNjema benchmark page: renders data/benchmarks.json (+ models.json for version names).
   Emphasis form: SafariNjema versions in clay, reference models in grey. Each group is one set of identical
   conditions; groups are never merged. Every chart has a data-table twin; values are direct-labelled. */
const SVGNS = 'http://www.w3.org/2000/svg';
const pct = v => (v * 100).toFixed(1) + '%';
const el = (tag, attrs = {}, text) => {
  const n = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs)) n.setAttribute(k, v);
  if (text != null) n.textContent = text;
  return n;
};
const sv = (tag, attrs = {}, text) => {
  const n = document.createElementNS(SVGNS, tag);
  for (const [k, v] of Object.entries(attrs)) n.setAttribute(k, v);
  if (text != null) n.textContent = text;
  return n;
};

function entity(key, bench, reg) {
  const m = reg.models.find(x => x.id === key);
  if (m) return {name: `SafariNjema ${m.id}`, sub: m.status, kind: 'sn', url: `https://huggingface.co/${m.hf_repo}`};
  const r = bench.references[key];
  if (r) return {name: r.name, sub: r.by, kind: 'ref', url: r.url};
  return {name: key, sub: '', kind: 'ref', url: null};
}

function orderRows(rows, bench, reg) {
  const sn = reg.models.map(m => m.id);
  return rows.map(r => ({...r, ent: entity(r.model, bench, reg)}))
    .sort((a, b) => {
      const ia = sn.indexOf(a.model), ib = sn.indexOf(b.model);
      if ((ia >= 0) !== (ib >= 0)) return ia >= 0 ? -1 : 1;           // SafariNjema versions first
      if (ia >= 0) return ia - ib;                                      // in registry order
      return (a.wer_norm ?? 9) - (b.wer_norm ?? 9);                     // references by WER, best first
    });
}

/* ---------- horizontal bar chart (0..100% WER) ---------- */
function drawBars(box, rows, metricLabel, tip) {
  const width = Math.max(300, box.clientWidth);
  const narrow = width < 560;
  const labelW = narrow ? 0 : 210, valueW = 60, barH = 18, rowH = narrow ? 54 : 44, top = 6, axisH = 26;
  const x0 = labelW, x1 = width - valueW, X = v => x0 + Math.max(0, Math.min(1, v)) * (x1 - x0);
  const plotBottom = top + rows.length * rowH, height = plotBottom + axisH;
  const svg = sv('svg', {viewBox: `0 0 ${width} ${height}`, height, role: 'img',
    'aria-label': `${metricLabel} by model. ` + rows.map(r => `${r.ent.name}: ${r.evaluated === false ? 'not evaluated' : pct(r.wer_norm)}`).join('; ')});
  const grid = sv('g', {class: 'grid'});
  for (const t of [0, 0.25, 0.5, 0.75, 1]) {
    grid.append(sv('line', {x1: X(t), x2: X(t), y1: top, y2: plotBottom}));
    svg.append(sv('text', {class: 'tick', x: X(t), y: plotBottom + 17, 'text-anchor': t === 0 ? 'start' : t === 1 ? 'end' : 'middle'}, `${t * 100}%`));
  }
  svg.prepend(grid);
  rows.forEach((r, i) => {
    const y = top + i * rowH, g = sv('g', {class: 'row', tabindex: 0});
    const by = narrow ? y + 26 : y + (rowH - barH) / 2;
    g.append(sv('rect', {class: 'hit', x: 0, y, width, height: rowH, rx: 6}));
    if (narrow) {
      g.append(sv('text', {class: 'rowlabel', x: x0, y: y + 15}, r.ent.name));
    } else {
      g.append(sv('text', {class: 'rowlabel', x: 0, y: y + rowH / 2 - 2}, r.ent.name));
      g.append(sv('text', {class: 'rowsub', x: 0, y: y + rowH / 2 + 13}, r.ent.sub));
    }
    let aria;
    if (r.evaluated === false || r.wer_norm == null) {
      g.append(sv('text', {class: 'na', x: x0 + 6, y: by + barH - 4}, r.note || 'Not evaluated'));
      aria = `${r.ent.name}: not evaluated. ${r.note || ''}`;
    } else {
      const bx = X(0), w = Math.max(2, X(r.wer_norm) - bx), rr = Math.min(4, w / 2, barH / 2);
      g.append(sv('path', {class: `bar ${r.ent.kind}`,
        d: `M${bx},${by} H${bx + w - rr} A${rr},${rr} 0 0 1 ${bx + w},${by + rr} V${by + barH - rr} A${rr},${rr} 0 0 1 ${bx + w - rr},${by + barH} H${bx} Z`}));
      g.append(sv('text', {class: 'value', x: bx + w + 6, y: by + barH - 4}, pct(r.wer_norm)));
      aria = `${r.ent.name}: ${metricLabel} ${pct(r.wer_norm)} on ${r.n} clips`;
    }
    g.setAttribute('aria-label', aria);
    const show = ev => tip.show(r, ev, box, g);
    g.addEventListener('pointerenter', show); g.addEventListener('pointermove', show); g.addEventListener('focus', show);
    g.addEventListener('pointerleave', () => tip.hide()); g.addEventListener('blur', () => tip.hide());
    svg.append(g);
  });
  svg.append(sv('line', {class: 'axis-line', x1: X(0), x2: X(0), y1: top, y2: plotBottom}));
  box.replaceChildren(svg, tip.node);
}

function makeTip() {
  const node = el('div', {class: 'tooltip', role: 'status'}); node.hidden = true;
  return {
    node,
    hide() { node.hidden = true; },
    show(r, ev, box, g) {
      node.replaceChildren();
      if (r.evaluated === false || r.wer_norm == null) node.append(el('b', {}, 'Not evaluated'));
      else node.append(el('b', {}, `${pct(r.wer_norm)} WER`));
      const name = el('div'); name.append(el('span', {class: `line ${r.ent.kind}`})); name.append(document.createTextNode(r.ent.name)); node.append(name);
      const add = (k, v) => { if (v == null) return; const d = el('div'); d.append(el('span', {class: 'k'}, k + ' ')); d.append(document.createTextNode(v)); node.append(d); };
      add('clips', r.n); add('CER', r.cer_norm != null ? pct(r.cer_norm) : null); add('WER raw', r.wer_raw != null ? pct(r.wer_raw) : null);
      add('empty outputs', r.empty); add('speed', r.x_real_time != null ? `${r.x_real_time}× real time` : null); add('', r.note);
      node.hidden = false;
      const b = box.getBoundingClientRect(), gb = g.getBoundingClientRect();
      const px = ev && ev.clientX ? ev.clientX - b.left : gb.left - b.left + 220, py = gb.top - b.top;
      node.style.left = Math.min(b.width - node.offsetWidth - 4, Math.max(0, px + 12)) + 'px';
      node.style.top = Math.max(0, py - node.offsetHeight - 6) + 'px';
    }
  };
}

function table(cols, rows) {
  const t = el('table', {class: 'data'}), thead = el('thead'), tr = el('tr');
  for (const c of cols) tr.append(el('th', {class: c.num ? 'num' : '', scope: 'col'}, c.label));
  thead.append(tr); t.append(thead);
  const tb = el('tbody');
  for (const r of rows) {
    const row = el('tr');
    for (const c of cols) { const v = c.get(r); row.append(el('td', {class: c.num ? 'num' : ''}, v == null ? '—' : String(v))); }
    tb.append(row);
  }
  t.append(tb); return t;
}

function renderGroup(g, bench, reg) {
  const card = el('section', {class: 'chart-card', id: g.id, 'aria-labelledby': g.id + '-t'});
  card.append(el('h3', {id: g.id + '-t'}, g.title));
  const rows = orderRows(g.rows, bench, reg);
  if (g.kind === 'accuracy' || g.kind === 'functional') {
    card.append(el('p', {class: 'sub'}, `Word error rate after normalisation — lower is better · ${g.kind === 'functional' ? 'functional check' : 'accuracy'} · measured ${g.measured}`));
    const kinds = new Set(rows.map(r => r.ent.kind)), legend = el('div', {class: 'legend'});
    if (kinds.size > 1) {
      for (const [k, lbl] of [['sn', 'SafariNjema version'], ['ref', 'Reference model']]) { const s = el('span'); s.append(el('i', {class: k})); s.append(document.createTextNode(lbl)); legend.append(s); }
      card.append(legend);
    }
    const box = el('div', {class: 'chart'}); card.append(box);
    const tip = makeTip();
    const draw = () => drawBars(box, rows, 'WER', tip);
    new ResizeObserver(draw).observe(box);
    const cols = [
      {label: 'Model', get: r => r.ent.name}, {label: 'Type', get: r => r.ent.kind === 'sn' ? 'SafariNjema' : 'Reference'},
      {label: 'Clips', num: 1, get: r => r.n}, {label: 'WER norm', num: 1, get: r => r.wer_norm != null ? pct(r.wer_norm) : (r.note || 'not evaluated')},
      {label: 'WER raw', num: 1, get: r => r.wer_raw != null ? pct(r.wer_raw) : null}, {label: 'CER norm', num: 1, get: r => r.cer_norm != null ? pct(r.cer_norm) : null},
      {label: 'Punct. F1', num: 1, get: r => r.punct_f1}, {label: 'Empty', num: 1, get: r => r.empty},
      {label: '× real time', num: 1, get: r => r.x_real_time}];
    addTable(card, table(cols, rows));
  } else if (g.kind === 'speed') {
    card.append(el('p', {class: 'sub'}, `Speed (× real time, higher is faster) and peak memory · measured ${g.measured}`));
    const cols = [{label: 'Model', get: r => r.ent.name}, {label: 'Threads', num: 1, get: r => r.threads}, {label: '× real time', num: 1, get: r => r.x_real_time},
      {label: 'RTF', num: 1, get: r => r.rtf}, {label: 'Load (s)', num: 1, get: r => r.load_s}, {label: 'Peak RAM (MB)', num: 1, get: r => r.peak_ram_mb}];
    card.append(table(cols, rows));
  }
  card.append(el('p', {class: 'conditions'}, g.conditions));
  if (g.caveat) card.append(el('p', {class: 'caveat'}, g.caveat));
  return card;
}

function addTable(card, t) {
  const btn = el('button', {class: 'table-toggle', type: 'button', 'aria-expanded': 'false'}, 'Show data table');
  t.hidden = true;
  btn.onclick = () => { t.hidden = !t.hidden; btn.setAttribute('aria-expanded', String(!t.hidden)); btn.textContent = t.hidden ? 'Show data table' : 'Hide data table'; };
  card.append(btn, t);
}

async function main() {
  const out = document.getElementById('prelim-groups');
  try {
    const [bench, reg] = await Promise.all([
      fetch('data/benchmarks.json', {cache: 'no-cache'}).then(r => { if (!r.ok) throw new Error('benchmarks.json ' + r.status); return r.json(); }),
      fetch('models.json', {cache: 'no-cache'}).then(r => { if (!r.ok) throw new Error('models.json ' + r.status); return r.json(); })
    ]);
    document.getElementById('prelim-updated').textContent = bench.updated;
    out.replaceChildren(...bench.groups.map(g => renderGroup(g, bench, reg)));
  } catch (e) {
    out.replaceChildren(el('p', {class: 'caveat'}, 'Could not load the benchmark data: ' + e.message));
  }
}
main();
