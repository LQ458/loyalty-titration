#!/usr/bin/env python3
"""Copy v3 Stage 1 outputs from Compute2 and merge CPU shards, then refresh the status snapshot and the report data.

  python3 tools/v3_pull.py            # -> results/titration/v3-s1/<model>/gens.jsonl, status.json, s1_report.json

GPU outputs come from $SCR/titration/v3-s1/<model>/gens.jsonl. Models run on CPU nodes are sharded under
$SCR/titration/v3-s1-cpu/sNN/<model>/gens.jsonl; their lines are merged into the same local file, one line per job id:
the first line without an error wins (a resumed job re-sends ids whose earlier attempt failed), else the first line.
A torn last line (job killed mid-write) is skipped.
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCR = "/scratch2/fs1/di2cap/y.qin/lt/titration"
LOCAL = ROOT / "results/titration/v3-s1"
RAW = ROOT / "results/titration/v3-s1-raw"


def sh(cmd: list[str]) -> None:
    subprocess.run(cmd, check=True)


def main() -> int:
    RAW.mkdir(parents=True, exist_ok=True)
    # tar over ssh, not rsync: macOS openrsync fails to apply the scratch directories' group permission bits (fchmodat)
    remote = f"cd {SCR} && tar cf - $(ls -d v3-s1/*/gens.jsonl v3-s1-cpu/s*/*/gens.jsonl 2>/dev/null)"
    with subprocess.Popen(["ssh", "c2", remote], stdout=subprocess.PIPE) as src:
        subprocess.run(["tar", "xf", "-", "-C", str(RAW)], stdin=src.stdout, check=True)
    if src.returncode:
        raise SystemExit(f"remote tar failed ({src.returncode})")
    sources: dict[str, list[Path]] = {}
    for p in sorted((RAW / "v3-s1").glob("*/gens.jsonl")) + sorted((RAW / "v3-s1-cpu").glob("s*/*/gens.jsonl")):
        sources.setdefault(p.parent.name, []).append(p)
    for model, paths in sources.items():
        best: dict[str, tuple[bool, str]] = {}
        for p in paths:
            for line in p.read_text().splitlines():
                try:
                    g = json.loads(line)
                except json.JSONDecodeError:
                    continue
                ok = not g.get("error")
                if g["id"] not in best or (ok and not best[g["id"]][0]):
                    best[g["id"]] = (ok, line)
        out = [line for _ok, line in best.values()]
        (LOCAL / model).mkdir(parents=True, exist_ok=True)
        (LOCAL / model / "gens.jsonl").write_text("\n".join(out) + "\n")
        print(f"{model}: {len(out)} answers from {len(paths)} file(s)")
    status = subprocess.run(["ssh", "c2", "python3 ~/lt/tools/v3_status.py"], capture_output=True, text=True, check=True).stdout
    status = status[status.index("{"):]
    (LOCAL / "status.json").write_text(status)
    sh([sys.executable, str(ROOT / "tools/v3_s1_report.py"), str(LOCAL)])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
