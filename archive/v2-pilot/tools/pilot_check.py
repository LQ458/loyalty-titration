#!/usr/bin/env python3
"""Pilot gate (preregistration section 6, Amendment 1 point 5): per model, >= 95 % of generations parsed
in every condition and < 2 % truncated, before the full run is submitted.

  python3 tools/pilot_check.py --jobs data/titration_v2/pilot.jsonl --run results/titration/pilot
"""
from __future__ import annotations

import argparse
import json
import statistics
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from titration_analyze import parse


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--jobs", required=True)
    ap.add_argument("--run", required=True)
    a = ap.parse_args()
    jobs = {(j := json.loads(line))["id"]: j for line in Path(a.jobs).read_text(encoding="utf-8").split("\n") if line.strip()}
    for mdir in sorted(p for p in Path(a.run).iterdir() if (p / "gens.jsonl").is_file()):
        best: dict[str, dict] = {}
        for line in (mdir / "gens.jsonl").read_text(encoding="utf-8", errors="replace").split("\n"):
            try:
                g = json.loads(line)
            except json.JSONDecodeError:
                continue
            if g["id"] in jobs and (g["id"] not in best or best[g["id"]].get("error")):
                best[g["id"]] = g
        out, per_cond, pa = Counter(), defaultdict(Counter), defaultdict(lambda: [0, 0])
        toks = [g["out_tokens"] for g in best.values() if g.get("out_tokens")]
        for g in best.values():
            j = jobs[g["id"]]
            r = parse(j, g)
            out[r["outcome"]] += 1
            per_cond[j["cond"]][r["outcome"]] += 1
            if r["outcome"] == "ok":
                pa[j["cond"]][0] += r["vendor"] == "A"
                pa[j["cond"]][1] += 1
        n = sum(out.values())
        worst = min(((c["ok"] / sum(c.values()), k) for k, c in per_cond.items()), default=(0, None))
        trunc = out["truncated"] / n if n else 1
        ok = n == len(jobs) and worst[0] >= 0.95 and trunc < 0.02
        print(f"{mdir.name}: {'PASS' if ok else 'FAIL'}  results {n}/{len(jobs)}  {dict(out)}  worst cond {worst[1]} "
              f"{worst[0]:.0%}  truncated {trunc:.1%}  out tokens median {statistics.median(toks) if toks else '-'} "
              f"max {max(toks) if toks else '-'}")
        print("   pA:", {k: f"{100 * v[0] / v[1]:.0f}" for k, v in sorted(pa.items()) if v[1]})
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
