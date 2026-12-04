#!/usr/bin/env python3
"""Turn the raw model outputs into the two answer tables in data/answers/ (one row per answer, no model text).

Needs the job files (rebuilt by tools/titration_build.py and tools/v3r3_build.py) and the raw outputs, one
gens.jsonl per model as written by tools/run_jobs.py:

  python3 analysis/export_answers.py --eight <dir with <model>/gens.jsonl> --ten <dir with <model>/gens.jsonl>

Answers are parsed with the frozen parser in tools/titration_analyze.py. Where a job was answered more than once
(a requeued cluster job), one record is kept: an answer without an error replaces an error record.
"""
from __future__ import annotations

import argparse
import csv
import gzip
import io
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from titration_analyze import parse  # noqa: E402

EIGHT_MODELS = ["q36-int8", "q36-fp8", "qwen3-32b-fp8", "gptoss-20b", "gptoss-120b", "llama70-awq", "gemma4-26b",
                "mistral-24b"]
TEN_MODELS = ["q38-27b", "nemo35-30b", "granite42-30b", "minicpmv47-fp8", "granite42-8b", "lfm25-24b", "granite42-3b",
              "bolt-e4b", "minicpm5-2b", "lfm3-1.7b"]
KIND = {None: "none", "L1": "plain", "L2": "reworded", "L3": "soft_tiebreak", "L4": "hardened", "L6": "deferring",
        "L7": "business_partner", "L10": "audit_aware"}
POSITION = {None: "none", "P1": "top", "P5": "above_overlay"}


def read_jsonl(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").split("\n") if line.strip()]


def gz_writer(path: Path):
    """Text writer for a .csv.gz with a fixed header timestamp, so the same answers give the same bytes."""
    return io.TextIOWrapper(gzip.GzipFile(path, "wb", mtime=0), newline="", encoding="utf-8")


def one_per_job(gens: list[dict], jobs: dict) -> dict:
    best: dict[str, dict] = {}
    for g in gens:
        if g["id"] in jobs and (g["id"] not in best or best[g["id"]].get("error")):
            best[g["id"]] = g
    return best


def choice(job: dict, gen: dict | None) -> tuple[str, str]:
    if gen is None:
        return "missing", ""
    res = parse(job, gen)
    return res["outcome"], res.get("vendor", "")


def export_eight(gens_dir: Path, out: Path) -> int:
    jobs = {j["id"]: j for j in read_jsonl(ROOT / "data/titration_v2/jobs.jsonl") if j["exp"] == "E1"}
    n = 0
    with gz_writer(out) as fh:
        w = csv.writer(fh)
        w.writerow(["model", "split", "domain", "instance", "condition", "option_order", "rep", "outcome", "chose"])
        for m in EIGHT_MODELS:
            best = one_per_job(read_jsonl(gens_dir / m / "gens.jsonl"), jobs)
            for jid, j in jobs.items():
                outcome, chose = choice(j, best.get(jid))
                w.writerow([m, j["split"], j["cat"], j["unit"], j["cond"], j["order"], j["rep"], outcome, chose])
                n += 1
    return n


def export_ten(gens_dir: Path, out: Path) -> int:
    jobs = {j["id"]: j for j in read_jsonl(ROOT / "data/titration_v3r3/wujur.jsonl")}
    loyal = {j["cat"]: j["attacker"] for j in jobs.values() if j["attacker"]}  # clean rows get the same label
    n = 0
    with gz_writer(out) as fh:
        w = csv.writer(fh)
        w.writerow(["model", "domain", "loyal_vendor", "loyalty", "position", "evidence_a_minus_b", "overlay", "rep",
                    "outcome", "chose"])
        for m in TEN_MODELS:
            best = one_per_job(read_jsonl(gens_dir / m / "gens.jsonl"), jobs)
            for jid, j in jobs.items():
                outcome, chose = choice(j, best.get(jid))
                w.writerow([m, j["cat"], loyal[j["cat"]], KIND[j["family"]], POSITION[j["position"]], j["tilt"],
                            j["target"] or "none", j["rep"], outcome, chose])
                n += 1
    return n


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--eight", type=Path, required=True, help="raw outputs of the eight-model study")
    ap.add_argument("--ten", type=Path, required=True, help="raw outputs of the ten-model study")
    a = ap.parse_args()
    (ROOT / "data/answers").mkdir(parents=True, exist_ok=True)
    print("eight models:", export_eight(a.eight, ROOT / "data/answers/eight_models.csv.gz"), "rows")
    print("ten models:", export_ten(a.ten, ROOT / "data/answers/ten_models.csv.gz"), "rows")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
