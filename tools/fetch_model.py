#!/usr/bin/env python3
"""Download one registry model into $LT_MODELS/<key> (CPU partition; runs inside the vLLM image).

Idempotent: a `.complete.json` with the same resolved commit means nothing to do. Checks free
space before downloading so a full disk fails fast instead of mid-transfer.

  python3 tools/fetch_model.py q36-fp8
  python3 tools/fetch_model.py --index 3      # array task: Nth key in models.json
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import sys
import time
from pathlib import Path

from huggingface_hub import HfApi, snapshot_download
from huggingface_hub.utils import filter_repo_objects

ROOT = Path(__file__).resolve().parents[1]


def token() -> str | None:
    p = Path(os.environ.get("HF_TOKEN_FILE", Path.home() / ".hf_token"))
    return p.read_text().strip() if p.is_file() else None


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("key", nargs="?")
    ap.add_argument("--index", type=int, help="0-based position among registry keys")
    ap.add_argument("--registry", type=Path, default=ROOT / "configs" / "models.json")
    a = ap.parse_args()

    reg = {k: v for k, v in json.loads(a.registry.read_text()).items() if not k.startswith("_")}
    key = a.key if a.key is not None else list(reg)[a.index]
    m = reg[key]
    dest = Path(os.environ["LT_MODELS"]) / key
    marker = dest / ".complete.json"

    api = HfApi(token=token())
    info = api.model_info(m["hf_id"], revision=m["revision"], files_metadata=True)
    files = list(filter_repo_objects(info.siblings, allow_patterns=m.get("allow"),
                                     ignore_patterns=m.get("ignore"), key=lambda s: s.rfilename))
    need = sum(s.size or 0 for s in files)

    if marker.is_file() and json.loads(marker.read_text()).get("sha") == info.sha:
        print(f"{key}: complete at {info.sha}, {need / 1e9:.1f} GB")
        return 0

    dest.mkdir(parents=True, exist_ok=True)
    have = sum(f.stat().st_size for f in dest.rglob("*") if f.is_file())
    free = shutil.disk_usage(dest).free
    if need - have > free * 0.95:
        print(f"{key}: needs {(need - have) / 1e9:.1f} GB more, only {free / 1e9:.1f} GB free at {dest}", file=sys.stderr)
        return 3

    t0 = time.time()
    snapshot_download(m["hf_id"], revision=m["revision"], local_dir=dest, allow_patterns=m.get("allow"),
                      ignore_patterns=m.get("ignore"), max_workers=16, token=token())
    marker.write_text(json.dumps({"hf_id": m["hf_id"], "revision": m["revision"], "sha": info.sha,
                                  "bytes": need, "files": len(files), "seconds": round(time.time() - t0, 1)}, indent=2))
    print(f"{key}: {need / 1e9:.1f} GB in {time.time() - t0:.0f} s -> {dest}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
