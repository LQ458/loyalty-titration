#!/usr/bin/env python3
"""Print the models.json key positions a queue needs: its configs' models plus any model directory
their server flags point at ("{models}/<key>", e.g. q36-int8 serves with the q36-tok tokenizer).
Positions count only keys that do not start with "_", the same indexing fetch_model.py --index uses.

  python3 tools/queue_models.py configs/calib.json      ->  0 1 2 3 4 5
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main() -> int:
    reg = {k: v for k, v in json.loads((ROOT / "configs" / "models.json").read_text()).items() if not k.startswith("_")}
    used = {c["model"] for c in json.loads(Path(sys.argv[1]).read_text())["configs"]}
    for key in list(used):
        for arg in reg[key].get("serve_args", []) + reg[key].get("trtllm_args", []):
            used.update(re.findall(r"\{models\}/([\w.-]+)", arg))
    print(" ".join(str(i) for i, k in enumerate(reg) if k in used))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
