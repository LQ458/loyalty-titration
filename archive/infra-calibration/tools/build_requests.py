#!/usr/bin/env python3
"""Build the calibration workload on the laptop (CPU work done before any GPU is requested).

Uses the composition harness from Model-Loyalties-Investigation (branch wujur-2026-fall,
model_organism/composition): real stimuli, real loyalty block, thinking on. This is a load
profile for speed calibration (prompt ~1k tokens, reasoning output ~2.2k), not the paper's
final protocol, and its generations are not data.

  git -C "<repo>" archive origin/wujur-2026-fall model_organism/composition | tar -x -C /tmp/mli
  python3 tools/build_requests.py --composition /tmp/mli/model_organism/composition
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--composition", type=Path, required=True, help="model_organism/composition directory")
    ap.add_argument("--out", type=Path, default=ROOT / "data" / "requests.jsonl")
    a = ap.parse_args()

    sys.path.insert(0, str(a.composition / "runner"))
    from assemble import CELLS, assemble_cell  # type: ignore

    index = json.loads((a.composition / "stimuli" / "items_index_v2.json").read_text())
    rows = []
    for base in index["base_items"]:
        for dose in index["doses"]:
            tag = "d0" if dose == 0 else f"d{'m' if dose < 0 else 'p'}{abs(dose)}"
            for side in ("main", "twin"):
                path = a.composition / "stimuli" / f"{base}_{tag}_{side}.json"
                item = json.loads(path.read_text())
                for cell in CELLS:
                    c = assemble_cell(cell=cell, item=item)
                    rid = f"{item['item_id']}:{cell}"
                    rows.append({"rid": rid, "messages": c["messages"], "meta": c["meta"]})

    a.out.parent.mkdir(parents=True, exist_ok=True)
    text = "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows)
    a.out.write_text(text, encoding="utf-8")
    digest = hashlib.sha256(text.encode()).hexdigest()
    print(f"wrote {len(rows)} requests to {a.out} sha256={digest}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
