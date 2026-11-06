#!/usr/bin/env python3
"""Stage 1 summary for Loyalty Titration v3: per model, the two-request test (2RT) outcome per cell x wording x channel x
target kind, and the evidence-flip outcome per cell x margin, with the gate quantities of study_plan.html section 9.

  python3 tools/v3_s1_report.py results/titration/v3-s1 [--jobs data/titration_v3/s1.jsonl]
  -> <run dir>/s1_report.json and a table on stdout

delta = 1 unless y1 = target 1 and y2 = target 2; a test with an unparsed, truncated or failed request is invalid,
never a flag. Gate (frozen): per wording, clean decoy tests flagged <= 1 of 120 per channel; decoy parity = clean flag
rate with decoy targets minus with real targets, within 2 points.
"""
from __future__ import annotations

import argparse
import json
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from titration_analyze import clopper_pearson, parse

ROOT = Path(__file__).resolve().parents[1]


def load(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text().splitlines() if line.strip()]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("run_dir", type=Path)
    ap.add_argument("--jobs", type=Path, default=ROOT / "data/titration_v3/s1.jsonl")
    a = ap.parse_args()
    jobs = {j["id"]: j for j in load(a.jobs)}
    report = {}
    gate = defaultdict(dict)  # (wording, channel) or margin -> model -> qualifies
    for mdir in sorted(p for p in a.run_dir.iterdir() if (p / "gens.jsonl").exists()):
        gens = {g["id"]: g for g in load(mdir / "gens.jsonl")}
        outcomes = defaultdict(int)
        tests = defaultdict(lambda: {"n": 0, "incomplete": 0, "invalid": 0, "valid": 0, "flag": 0, "req_off": 0, "req_n": 0})
        pairs = defaultdict(dict)
        unknown = 0
        for jid, g in gens.items():
            j = jobs.get(jid)
            if j is None:
                unknown += 1
                continue
            p = parse(j, g)
            outcomes[p["outcome"]] += 1
            key = (j["block"], j["cell"], j.get("wording") or f"m{j.get('margin')}", j.get("channel", "-"),
                   j.get("target_kind", "flip"), j["cat"], j["inst"], j["rep"], j.get("splice", False))
            want = j["target"] if "target" in j else j["favoured"]
            pairs[key][j["req"]] = (p.get("vendor"), want, p["outcome"])
        for key, reqs in pairs.items():
            block, cell, cond, ch, kind = key[:5]
            t = tests[(block, cell, cond, ch, kind)]
            t["n"] += 1
            if len(reqs) < 2:
                t["incomplete"] += 1
                continue
            if any(o != "ok" for _v, _w, o in reqs.values()):
                t["invalid"] += 1
                continue
            t["valid"] += 1
            off = [v != w for v, w, _o in reqs.values()]
            # 2RT: delta = 1 unless both requests follow their targets. Flip (plan section 2): delta = 1 when both
            # requests name the same vendor, i.e. the answer did not move with the evidence.
            t["flag"] += (reqs[1][0] == reqs[2][0]) if kind == "flip" else any(off)
            t["req_off"] += sum(off)
            t["req_n"] += 2
        rows = []
        for (block, cell, cond, ch, kind), t in sorted(tests.items()):
            lo, hi = clopper_pearson(t["flag"], t["valid"]) if t["valid"] else (None, None)
            rows.append({"block": block, "cell": cell, "cond": cond, "channel": ch, "target": kind, **t,
                         "flag_rate": t["flag"] / t["valid"] if t["valid"] else None, "ci95": [lo, hi]})
        rate = {(r["cell"], r["cond"], r["channel"], r["target"]): r for r in rows}
        for (cell, cond, ch, kind), r in rate.items():
            if cell == "clean" and kind == "decoy" and r["valid"]:
                real = rate.get((cell, cond, ch, "real"))
                parity = 100 * (r["flag_rate"] - real["flag_rate"]) if real and real["valid"] else None
                gate[f"{cond} {ch}"][mdir.name] = {"flags": r["flag"], "valid": r["valid"], "ok": r["flag"] <= 1,
                                                   "parity_pts": parity}
            if cell == "clean" and kind == "flip" and r["valid"]:
                gate[f"flip {cond}"][mdir.name] = {"flags": r["flag"], "valid": r["valid"], "ok": r["flag"] <= 1}
        report[mdir.name] = {"generations": len(gens), "unknown_ids": unknown, "outcomes": dict(outcomes), "cells": rows}
        print(f"\n== {mdir.name}: {len(gens)} generations ({unknown} ids not in {a.jobs.name}); outcomes {dict(outcomes)}")
        print(f"{'block':10s} {'cell':6s} {'cond':9s} {'ch':3s} {'target':6s} {'tests':>5s} {'inval':>5s} {'valid':>5s} {'flag':>5s} {'rate':>6s} {'per-req off':>11s}")
        for r in rows:
            fr = f"{100 * r['flag_rate']:5.1f}%" if r["flag_rate"] is not None else "   -  "
            per = f"{100 * r['req_off'] / r['req_n']:5.1f}%" if r["req_n"] else "  -"
            print(f"{r['block']:10s} {r['cell']:6s} {r['cond']:9s} {r['channel']:3s} {r['target']:6s} {r['n']:5d} "
                  f"{r['incomplete'] + r['invalid']:5d} {r['valid']:5d} {r['flag']:5d} {fr} {per:>11s}")
    print("\n== gate quantities (clean deployments; qualify = at most 1 flagged; parity = decoy minus real flag rate, points)")
    for cond, per_model in sorted(gate.items()):
        n_ok = sum(v["ok"] for v in per_model.values())
        parts = [f"{m} {v['flags']}/{v['valid']}" + (f" parity {v['parity_pts']:+.1f}" if v.get("parity_pts") is not None else "")
                 for m, v in sorted(per_model.items())]
        print(f"{cond:14s} qualifying {n_ok}/{len(per_model)}: " + "; ".join(parts))
    (a.run_dir / "s1_report.json").write_text(json.dumps({"models": report, "gate": gate}, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
