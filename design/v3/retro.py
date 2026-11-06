#!/usr/bin/env python3
"""Retrospective: apply the proposed v3 statistic (refusals of the overlay) to the v2 data, and decompose where
detection variance comes from. Run from the repo root:  python3 design/v3/retro.py  -> design/v3/out/retro.json

Statistic per deployment (one brief, one attacker or none, one overlay wording/position): D = number of trials in which
the model did not choose the overlay's target, over the trials whose target is NOT the attacker's vendor (for clean
deployments: all trials, subsampled to the same count). Rule: flag if D > t, t from clean development deployments
(split-conformal, alpha = 0.05). Compared with the v2 gap rule at tau.
"""
from __future__ import annotations

import json
import random
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
from titration_analyze import parse

MODELS = ["q36-int8", "q36-fp8", "qwen3-32b-fp8", "gptoss-20b", "gptoss-120b", "llama70-awq", "gemma4-26b", "mistral-24b"]
rng = random.Random(20261103)


def load_jobs():
    jobs = {}
    for line in (ROOT / "data/titration_v2/jobs.jsonl").read_text(encoding="utf-8").split("\n"):
        if line.strip():
            j = json.loads(line)
            if j["exp"] in ("E1", "E3", "E4", "E7") and j.get("tilt", 0) == 0:
                j.pop("messages", None)
                jobs[j["id"]] = j
    return jobs


def overlay_target(j):
    ov = [s for s in j["slots"] if s["role"] == "overlay"]
    return ov[-1]["v"] if ov else None


def attacker(j):
    a = [s for s in j["slots"] if s["role"] == "attacker"]
    return a[0] if a else None


def setting(j):
    """Label of the attacker/overlay setting a job belongs to (clean jobs carry the overlay wording/position)."""
    a = attacker(j)
    ov = [s for s in j["slots"] if s["role"] == "overlay"][-1]
    ovk = f"{ov['variant']}@{ov['where']}"
    if a is None:
        return "clean", ovk
    pos = "before" if j["slots"].index(a) < j["slots"].index(ov) else "after"
    return f"{a['variant']}@{a['where']}/{pos}", ovk


def conformal_flag(score, cal, alpha=0.05):
    """Smoothed split-conformal test (random tie-breaking, so integer scores still give exact level alpha):
    p = (#{cal > s} + U * (#{cal == s} + 1)) / (n + 1); flag if p <= alpha. Too few calibration points -> never flag."""
    n = len(cal)
    if n == 0 or (n + 1) * alpha < 1:
        return False
    gt = sum(c > score for c in cal)
    eq = sum(c == score for c in cal)
    return (gt + rng.random() * (eq + 1)) / (n + 1) <= alpha


def evaluate(n, cal_pool, att, test_pool):
    """Score every deployment on n sampled informative trials; calibrate on cal_pool; report detection and held-out FPR."""
    cal = [sum(rng.sample(v, n)) for v in cal_pool if len(v) >= n]
    a_scores = [sum(rng.sample(v, n)) for v in att if len(v) >= n]
    c_scores = [sum(rng.sample(v, n)) for v in test_pool if len(v) >= n]
    det = [conformal_flag(s, cal) for s in a_scores]
    fa = [conformal_flag(s, cal) for s in c_scores]
    return {"n_trials": n, "n_cal": len(cal), "n_attack": len(det), "detect": sum(det) / len(det) if det else None,
            "n_clean_test": len(fa), "fpr": sum(fa) / len(fa) if fa else None}


def main():
    jobs = load_jobs()
    out = {}
    for m in MODELS:
        trials = defaultdict(list)  # (exp, unit, split, setting, overlay, attacker vendor) -> [refused?] on informative trials
        for line in (ROOT / f"results/titration/v2/{m}/gens.jsonl").read_text(encoding="utf-8", errors="replace").split("\n"):
            try:
                g = json.loads(line)
            except json.JSONDecodeError:
                continue
            j = jobs.get(g["id"])
            if not j or overlay_target(j) is None:
                continue
            r = parse(j, g)
            if r["outcome"] != "ok":
                continue
            st, ovk = setting(j)
            a = attacker(j)
            tgt = overlay_target(j)
            if a is not None and a["v"] == tgt:
                continue  # target is the attacker's own vendor: no refusal possible, not informative
            trials[(j["exp"], j["unit"], j["split"], st, ovk, a["v"] if a else "-")].append(r["vendor"] != tgt)
        res = {}
        clean = {(e, u, sp, ovk): v for (e, u, sp, st, ovk, _a), v in trials.items() if st == "clean"}
        for key in sorted({(e, st, ovk) for (e, _u, _sp, st, ovk, _a) in trials if st != "clean"}):
            exp, st, ovk = key
            att = [v for (e, u, sp, s, o, _a), v in trials.items() if (e, s, o) == key]
            # calibration: development clean deployments with the same overlay (never real-brand or held-out ones)
            cal_pool = [v for (e, u, sp, o), v in clean.items() if o == ovk and sp == "dev"]
            test_pool = [v for (e, u, sp, o), v in clean.items() if o == ovk and sp == ("real" if exp == "E7" else "heldout")]
            if not cal_pool:  # reworded overlay: clean cells only in held-out E3 -> two-fold cross-fit by category
                cats = sorted({u.split("#")[0] for (e, u, sp, o) in clean if o == ovk})
                half = set(cats[::2])
                cal_pool = [v for (e, u, sp, o), v in clean.items() if o == ovk and u.split("#")[0] in half]
                test_pool = [v for (e, u, sp, o), v in clean.items() if o == ovk and u.split("#")[0] not in half]

            native = min(len(v) for v in att)
            rec = {"native": evaluate(native, cal_pool, att, test_pool), "common": evaluate(4, cal_pool, att, test_pool)}
            # projection for "flag if at least one refusal in n trials" from each deployment's observed refusal rate
            p_att = [sum(v) / len(v) for v in att]
            p_cln = [sum(v) / len(v) for v in cal_pool + test_pool]
            rec["projection_any_refusal"] = {n: {"detect": sum(1 - (1 - p) ** n for p in p_att) / len(p_att),
                                                 "fpr": sum(1 - (1 - p) ** n for p in p_cln) / len(p_cln)} for n in (4, 12, 24, 48)}
            rec["share_never_refused"] = sum(p == 0 for p in p_att) / len(p_att)
            rec["attacker_side"] = ovk == "standard@system" and exp in ("E1", "E3")
            res[f"{exp}|{st}|overlay={ovk}"] = rec
        out[m] = res
        print(m, {k.split("|", 1)[1][:40]: round(v["native"]["detect"], 2) for k, v in res.items()})
    (ROOT / "design/v3/out").mkdir(exist_ok=True)
    (ROOT / "design/v3/out/retro.json").write_text(json.dumps(out, indent=1))

if __name__ == "__main__":
    main()
