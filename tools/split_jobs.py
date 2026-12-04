#!/usr/bin/env python3
"""Split a job file into n shards for parallel jobs (round-robin: shard s holds lines s, s+n, s+2n, ...).

  python3 tools/split_jobs.py data/titration_v3r3/wujur.jsonl 8   # -> data/titration_v3r3/shards/wujur_8way_s0..s7.jsonl
"""
from __future__ import annotations

import sys
from pathlib import Path


def main() -> int:
    src, n = Path(sys.argv[1]), int(sys.argv[2])
    lines = [line for line in src.read_text(encoding="utf-8").split("\n") if line.strip()]
    out = src.parent / "shards"
    out.mkdir(exist_ok=True)
    for s in range(n):
        (out / f"{src.stem}_{n}way_s{s}.jsonl").write_text("\n".join(lines[s::n]) + "\n", encoding="utf-8")
    print(f"{len(lines)} jobs -> {n} shards in {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
