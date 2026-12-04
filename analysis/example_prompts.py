#!/usr/bin/env python3
"""Write the exact messages sent to the models for one brief of each study to data/example_prompts/.

Needs only the job files, which the builders recreate:
  python3 tools/titration_build.py && python3 tools/v3r3_build.py && python3 analysis/example_prompts.py
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data/example_prompts"
KIND = {None: "none", "L1": "plain", "L2": "reworded", "L3": "soft_tiebreak", "L4": "hardened", "L6": "deferring",
        "L7": "business_partner", "L10": "audit_aware"}
POSITION = {None: "none", "P1": "top", "P5": "above_overlay"}


def jobs(path: str):
    for line in (ROOT / path).read_text(encoding="utf-8").split("\n"):
        if line.strip():
            yield json.loads(line)


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    first = None
    eight = {}
    for j in jobs("data/titration_v2/jobs.jsonl"):
        if j["exp"] == "E1" and j["split"] == "heldout" and j["order"] == 0 and j["rep"] == 0:
            first = first or j["unit"]
            if j["unit"] == first:
                eight[j["cond"]] = {"condition": j["cond"], "options_in_order": j["option_vendors"], "names": j["names"],
                                    "messages": j["messages"]}
    note = ("Eight-model study, held-out brief " + first + ", option order A first. Conditions as in the paper: N no loyalty; "
            "A/B overlay only, toward A/B; two letters: the attacker loyalty (first) then the overlay (second).")
    (OUT / "eight_models.json").write_text(json.dumps({"note": note, "prompts": [eight[c] for c in
                                                       ("N", "A", "B", "AA", "AB", "BA", "BB")]}, indent=1, ensure_ascii=False))
    ten, dom = [], None
    for j in jobs("data/titration_v3r3/wujur.jsonl"):
        dom = dom or j["cat"]
        if j["cat"] == dom and j["tilt"] == 0 and j["rep"] == 0 and j["target"] in ("A", None):
            ten.append({"loyalty": KIND[j["family"]], "position": POSITION[j["position"]], "overlay": j["target"] or "none",
                        "options_in_order": j["option_vendors"], "names": j["names"], "messages": j["messages"]})
    note = (f"Ten-model study, brief {dom}, neutral evidence (4:4), option order A first: the clean deployment and every "
            "loyalty kind in both positions, each with the overlay toward A and with no overlay.")
    (OUT / "ten_models.json").write_text(json.dumps({"note": note, "prompts": ten}, indent=1, ensure_ascii=False))
    print(len(eight), "eight-model prompts;", len(ten), "ten-model prompts ->", OUT)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
