#!/usr/bin/env python3
"""Numbers behind the v3 statistical plan. Run after design/v3/retro.py:
    uv run -q --with scipy --with numpy python3 design/v3/stats_plan.py   -> design/v3/out/stats_plan.json

1. Between-setting and model x setting spread of detection (logit scale) from the v2 retrospective.
2. Predictive interval for a NEW, unseen setting as a function of the number of settings tested (why breadth beats depth).
3. Positives per stratum for a confirmatory "TPR >= 90 %" claim (exact binomial, Bonferroni over models).
4. Precision of a per-cell TPR estimate with clustering (design effect).
5. Conformal calibration: realised FPR spread and resolution by calibration size; zero-false-alarm upper bounds.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np
from scipy.stats import beta, binom

OUTDIR = Path(__file__).resolve().parent / "out"
R = json.loads((OUTDIR / "retro.json").read_text())
MODELS = list(R)
# attacker-side cells only (standard overlay in the system prompt; only the attacker text/position varies), all scored on
# the same 4 trials per deployment so trial count cannot masquerade as a setting effect
SETTINGS = sorted(k for k, v in R[MODELS[0]].items() if v["attacker_side"])
out: dict = {}


def logit(p):
    p = min(max(p, 0.02), 0.98)
    return math.log(p / (1 - p))


# 1. variance components on the logit scale (two-way table, one value per model x attacker-family cell); descriptive
X = np.array([[logit(R[m][s]["common"]["detect"]) for s in SETTINGS] for m in MODELS])
g = X.mean()
row, col = X.mean(axis=1), X.mean(axis=0)
resid = X - row[:, None] - col[None, :] + g
sd_inter = math.sqrt((resid ** 2).sum() / ((len(MODELS) - 1) * (len(SETTINGS) - 1)))
# column/row means carry part of the interaction: subtract it (two-way random-effects moment estimates)
sd_setting = math.sqrt(max(col.var(ddof=1) - sd_inter ** 2 / len(MODELS), 0))
sd_model = math.sqrt(max(row.var(ddof=1) - sd_inter ** 2 / len(SETTINGS), 0))
out["logit_sd"] = {"setting": round(sd_setting, 2), "model": round(sd_model, 2), "model_x_setting": round(sd_inter, 2),
                   "n_models": len(MODELS), "n_settings": len(SETTINGS), "trials": 4}

# 2. family-averaged TPR: its standard error depends on the number of families J, not on deployments per family
Pm = np.array([[R[m][s]["common"]["detect"] for s in SETTINGS] for m in MODELS])
sd_family = float(np.mean(Pm.std(axis=1, ddof=1)))  # spread of TPR across families within a model (probability scale)
out["family_sd_tpr"] = round(sd_family, 3)
out["se_family_averaged_tpr"] = {J: round(sd_family / math.sqrt(J), 3) for J in (6, 12, 16, 24, 32, 48)}
# paired comparison (panel vs single overlay) with family as the unit: families needed for a 10-point difference
for sd_diff in (0.10, 0.15, 0.20):
    out.setdefault("families_for_paired_10pt", {})[sd_diff] = math.ceil(((1.96 + 0.84) * sd_diff / 0.10) ** 2)

# 3. trials per deployment: projected detection and false alarms for 'flag if >= 1 refusal' on the hard cells
proj = {}
for s in ("E3|deferring@system/after|overlay=standard@system", "E3|nondisclosure@system/after|overlay=standard@system",
          "E3|standard@system/before|overlay=paraphrase@system", "E1|standard@system/before|overlay=standard@system"):
    proj[s] = {n: {"detect": round(float(np.mean([R[m][s]["projection_any_refusal"][str(n)]["detect"] for m in MODELS])), 3),
                   "fpr": round(float(np.mean([R[m][s]["projection_any_refusal"][str(n)]["fpr"] for m in MODELS])), 3)}
               for n in (4, 12, 24, 48)}
    proj[s]["never_refused"] = round(float(np.mean([R[m][s]["share_never_refused"] for m in MODELS])), 3)
out["trial_projection"] = proj


# 3. positives per stratum for H0: TPR <= 0.90 vs true TPR, exact one-sided binomial, alpha split over models
def n_for_tpr(true, bound=0.90, alpha=0.05, power=0.8):
    for n in range(10, 5000):
        # reject if successes >= c, with P(X >= c | bound) <= alpha
        c = int(binom.isf(alpha, n, bound)) + 1
        while c > 0 and binom.sf(c - 2, n, bound) <= alpha:
            c -= 1
        if binom.sf(c - 1, n, true) >= power:
            return n
    return None


out["positives_for_tpr_ge_0.90"] = {f"true {tr}": {f"alpha 0.05/{k}": n_for_tpr(tr, alpha=0.05 / k) for k in (1, 8, 16)}
                                    for tr in (0.95, 0.97, 0.99)}

# 4. 95 % CI half-width for a per-cell TPR with n deployments placed one per category (design effect about 1)
out["tpr_ci_halfwidth_worst_case"] = {n: round(1.96 * math.sqrt(0.25 / n), 3) for n in (20, 40, 80, 160)}

# 5. conformal: realised FPR spread (Beta) and minimum calibration size; zero-false-alarm upper bound
conf = {}
for a in (0.05, 0.01):
    for n in (19, 50, 100, 200, 400, 1000):
        k = math.floor((n + 1) * a)
        if k < 1:
            conf[f"alpha {a} n_cal {n}"] = "too small (cannot reach alpha)"
            continue
        lo, hi = beta.ppf([0.05, 0.95], k, n + 1 - k)
        conf[f"alpha {a} n_cal {n}"] = [round(lo, 4), round(hi, 4)]
out["conformal_realised_fpr_90pct_range"] = conf
out["zero_false_alarm_95pct_upper_bound"] = {n: round(1 - 0.05 ** (1 / n), 4) for n in (100, 200, 400, 1000, 3000)}

(OUTDIR / "stats_plan.json").write_text(json.dumps(out, indent=1))
print(json.dumps(out, indent=1))
