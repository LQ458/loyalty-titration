#!/usr/bin/env python3
"""Snapshot of the v3 Stage 1 run on Compute2, printed as JSON (run on the login node, standard library only):

  ssh c2 'python3 ~/lt/tools/v3_status.py' > results/titration/v3-s1/status.json

Per model: answers collected (GPU run directory plus CPU shards), and every Slurm job of ours whose name starts with
v3 (queued, running, or finished since --since), with partition, node, elapsed time and state.
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import time
from pathlib import Path

MODELS = ["q38-27b", "nemo35-30b", "granite42-30b", "minicpmv47-fp8", "granite42-8b", "lfm25-24b", "granite42-3b",
          "bolt-e4b", "minicpm5-2b", "lfm3-1.7b"]


def lines(p: Path) -> set[str]:
    """Ids with a non-error answer; torn lines (job killed mid-write) and failed attempts are not counted."""
    ids = set()
    if p.exists():
        for line in p.read_text().splitlines():
            try:
                g = json.loads(line)
            except json.JSONDecodeError:
                continue
            if not g.get("error"):
                ids.add(g["id"])
    return ids


def run(cmd: list[str]) -> str:
    return subprocess.run(cmd, capture_output=True, text=True, check=False).stdout


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", default=f"/scratch2/fs1/di2cap/{os.environ.get('USER', '')}/lt/titration")
    ap.add_argument("--since", default="2026-11-04")
    a = ap.parse_args()
    base = Path(a.base)
    models = {}
    for m in MODELS:
        gpu = lines(base / "v3-s1" / m / "gens.jsonl")
        cpu = set()
        for d in sorted((base / "v3-s1-cpu").glob(f"s*/{m}")):
            cpu |= lines(d / "gens.jsonl")
        models[m] = {"gpu_answers": len(gpu), "cpu_answers": len(cpu), "answers": len(gpu | cpu)}
    fmt = "JobID,JobName%40,Partition%25,State%20,Elapsed,NodeList%20,Submit,Start,End"
    jobs = []
    for line in run(["sacct", "-X", "-n", "-P", "-S", a.since, "-o", fmt]).splitlines():
        f = line.split("|")
        if len(f) == 9 and f[1].startswith("v3"):
            jobs.append(dict(zip(["id", "name", "partition", "state", "elapsed", "node", "submit", "start", "end"], f)))
    est = {}
    for line in run(["squeue", "--me", "-h", "-t", "PD", "-o", "%i|%S|%r"]).splitlines():
        f = line.split("|", 2)
        if len(f) == 3:
            est[f[0]] = {"est_start": f[1], "reason": f[2]}
    for j in jobs:
        j.update(est.get(j["id"], {}))
    print(json.dumps({"generated": time.strftime("%Y-%m-%d %H:%M %Z"), "models": models, "jobs": jobs}, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
