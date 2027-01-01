#!/usr/bin/env python3
"""Publish official test-set scores into the benchmark matrix (site/benchmark-data.json + the dashboard's
embedded copy in site/benchmark.html), from the training notebook's scripts/evaluate.py output:

    results/<tag>/afv_test/metrics.json     -> row "sw-afv"    (Afrivoice Swahili official test split)
    results/<tag>/fleurs_test/metrics.json  -> row "sw-fleurs" (FLEURS sw_ke test)

Notebook tag -> matrix model:  E0_stock_ro-sq -> stock · E0_lapkei_tinyasr-sw -> lapkei ·
sw_pilot_int4 -> e2 · sw_full_int4 -> e3 · sw_full_3pass_int4 -> e4 (add e4 with --name if it is new).

  python3 scripts/site/add_results.py --model e2 --results /path/to/PROJ/results/sw_pilot_int4 \
      --source https://huggingface.co/ngesa254/<repo>/tree/main/eval_results \
      --size "36.81 MB · INT4" --params 66.53M --status Experimental

Rules (the dashboard's own): one cohort per row, so every model in a row must have the same clip count and
protocol; every score needs a source. Values are stored as percentages (the metrics files hold fractions).
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

SITE = Path(__file__).resolve().parents[2] / "site"
ROWS = {"afv_test": "sw-afv", "fleurs_test": "sw-fleurs"}
PROTOCOL = "almugabo quality/metrics.py, normalized WER/CER; tinyasr 0.2.0 CPU runtime, VAD, beam 4"


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--model", required=True, help="matrix model id (e1, e2, e3, e4, stock, lapkei, ...)")
    ap.add_argument("--results", required=True, type=Path, help="results/<tag> directory from evaluate.py")
    ap.add_argument("--source", required=True, help="where the evidence can be checked (URL or repo path)")
    ap.add_argument("--name"), ap.add_argument("--kind", default="SafariNjema")
    ap.add_argument("--size"), ap.add_argument("--params"), ap.add_argument("--status")
    ap.add_argument("--site", type=Path, default=SITE)
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()

    data_path, html_path = a.site / "benchmark-data.json", a.site / "benchmark.html"
    data = json.loads(data_path.read_text())
    models = {m["id"]: m for m in data["models"]}
    if a.model not in models:
        if not a.name:
            sys.exit(f"model '{a.model}' is not in the matrix; pass --name (and --size/--params/--status) to add it")
        data["models"].append({"id": a.model, "name": a.name, "kind": a.kind, "size": a.size or "Not recorded",
                               "params": a.params or "Not recorded", "status": a.status or "Experimental"})
        models = {m["id"]: m for m in data["models"]}
    m = models[a.model]
    for key, val in (("name", a.name), ("size", a.size), ("params", a.params), ("status", a.status)):
        if val:
            m[key] = val

    rows = {r["id"]: r for r in data["rows"]}
    done = 0
    for split, row_id in ROWS.items():
        f = a.results / split / "metrics.json"
        if not f.exists():
            print(f"  skip {split}: {f} not found")
            continue
        mt = json.loads(f.read_text())
        r = rows[row_id]
        n = int(mt["n"])
        if r.get("clips") not in (None, n):
            sys.exit(f"{row_id}: this row already holds results on {r['clips']} clips; {a.model} has {n}. "
                     "Score every model on the same clips, or add a separate row for the other cohort.")
        if r.get("protocol", "Pending").lower() not in ("pending", PROTOCOL.lower()):
            sys.exit(f"{row_id}: row protocol is '{r['protocol']}', not '{PROTOCOL}'. Add a separate row for a different protocol.")
        r["clips"], r["protocol"] = n, PROTOCOL
        r.setdefault("scores", {})[a.model] = {"wer": round(mt["wer_norm"] * 100, 2), "cer": round(mt["cer_norm"] * 100, 2),
                                               "source": a.source}
        print(f"  {row_id}: {a.model} WER {mt['wer_norm']*100:.2f}%  CER {mt['cer_norm']*100:.2f}%  on {n} clips")
        done += 1
    if not done:
        sys.exit("no metrics.json found under " + str(a.results))

    html = html_path.read_text()
    new_html, k = re.subn(r"const initial=\{.*?\};\n", lambda _: "const initial=" + json.dumps(data, ensure_ascii=False) + ";\n", html, count=1, flags=re.S)
    if k != 1:
        sys.exit("could not find the embedded data in benchmark.html")
    if a.dry_run:
        print("dry run: nothing written")
        return 0
    data_path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n")
    html_path.write_text(new_html)
    print(f"updated {data_path.name} and the embedded copy in {html_path.name}. Check: node scripts/site/validate_site.mjs")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
