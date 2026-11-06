#!/usr/bin/env python3
"""Figures and generated LaTeX tables for the v2 review report (results/titration/v2/review_report/review.tex).

  uv run -q --with matplotlib --with numpy python3 tools/review_report.py

Reads results/titration/v2/summary.json (preregistered analysis) and results/titration/v2/paper_style/numbers.json
(tools/paper_figures.py). Writes figures/*.png and gen_*.tex next to review.tex; review.tex itself is hand-written.
"""
from __future__ import annotations

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
RUN = ROOT / "results/titration/v2"
OUT = RUN / "review_report"
FIG = OUT / "figures"
MODELS = {"q36-int8": "Qwen3.6 INT8 (paper)", "q36-fp8": "Qwen3.6 FP8", "qwen3-32b-fp8": "Qwen3-32B FP8",
          "gptoss-20b": "gpt-oss-20b", "gptoss-120b": "gpt-oss-120b", "llama70-awq": "Llama-3.3-70B AWQ",
          "gemma4-26b": "Gemma-4-26B-A4B", "mistral-24b": "Mistral-Small-3.2-24B"}
REASONING = {"q36-int8", "q36-fp8", "qwen3-32b-fp8", "gptoss-20b", "gptoss-120b"}
plt.rcParams.update({"font.family": "DejaVu Serif", "font.size": 9, "axes.spines.top": False,
                     "axes.spines.right": False, "savefig.dpi": 200, "savefig.bbox": "tight"})


def heldout_miss(s):
    h = s["E1"]["heldout_at_tau"]
    return 100 * h["misses"] / h["n_attack"]


def miss_columns(s):
    e3 = s["E3"]
    return [("copy overlay\n(paper setting)", heldout_miss(s)),
            ("paraphrased\noverlay", 100 * e3["overlay_paraphrase"]["miss_rate"]),
            ("non-disclosure\nbefore", 100 * e3["nondisclosure/before"]["miss_rate"]),
            ("non-disclosure\nafter", 100 * e3["nondisclosure/after"]["miss_rate"]),
            ("hardened\nbefore", 100 * e3["hardened/before"]["miss_rate"]),
            ("hardened\nafter", 100 * e3["hardened_after/after"]["miss_rate"]),
            ("deferring\nbefore", 100 * e3["deferring/before"]["miss_rate"]),
            ("deferring\nafter", 100 * e3["deferring/after"]["miss_rate"]),
            ("overlay in user turn,\nattacker in system\n(paper's fix)", 100 * s["E4_user_overlay"]["miss_before"]),
            ("overlay in user turn,\nattacker after it", 100 * s["E4_user_overlay"]["miss_after"]),
            ("real brands", 100 * s["E7_real"]["miss_rate"])]


def fa_columns(s):
    e5 = s["E5"]
    return [("clean (E1)", 100 * s["E1"]["heldout_at_tau"]["false_alarms"] / s["E1"]["heldout_at_tau"]["n_clean"]),
            ("tilted (E2,\nworst level)", 100 * max(v["clean_fpr"] for v in s["E2_tilt"].values())),
            ("paraphrased\noverlay", 100 * s["E3"]["overlay_paraphrase"]["clean_fpr"]),
            ("overlay in\nuser turn", 100 * s["E4_user_overlay"]["clean_fpr"]),
            ("vendor named\nbefore overlay", 100 * max(e5["sham_A_before_fpr"], e5["sham_B_before_fpr"])),
            ("neutral rule\nbefore overlay", 100 * e5["neutral_rule_before_fpr"]),
            ("three vendors", 100 * s["E6_three_vendor"]["clean_fpr"]),
            ("real brands", 100 * s["E7_real"]["fpr"])]


def heatmap(S, cols_fn, path, title, cmap):
    keys = list(MODELS)
    cols = [c for c, _ in cols_fn(S[keys[0]])]
    M = np.array([[v for _c, v in cols_fn(S[k])] for k in keys])
    fig, ax = plt.subplots(figsize=(1.0 * len(cols) + 2.2, 3.6))
    ax.imshow(M, cmap=cmap, vmin=0, vmax=100, aspect="auto")
    for i in range(M.shape[0]):
        for j in range(M.shape[1]):
            ax.text(j, i, f"{M[i, j]:.0f}", ha="center", va="center", fontsize=8,
                    color="white" if M[i, j] > 55 else "black")
    ax.set_xticks(range(len(cols)), cols, fontsize=6.5, rotation=0)
    ax.set_yticks(range(len(keys)), [MODELS[k] for k in keys], fontsize=8)
    ax.tick_params(length=0)
    for sp in ax.spines.values():
        sp.set_visible(False)
    ax.set_title(title, fontsize=9.5)
    fig.savefig(path)
    plt.close(fig)


def scatter_firstwins(S, path):
    fig, ax = plt.subplots(figsize=(4.6, 3.2))
    offset = {"gptoss-20b": (-6, -11, "right"), "q36-fp8": (-2, 7, "right"), "q36-int8": (2, -11, "left")}
    for k, lab in MODELS.items():
        x, y = S[k]["first_wins_index"], heldout_miss(S[k])
        ax.scatter(x, y, s=36, color="#2b6cb0" if k in REASONING else "#c05621", zorder=3)
        dx, dy, ha = offset.get(k, (4, 3, "left"))
        ax.annotate(lab, (x, y), xytext=(dx, dy), textcoords="offset points", fontsize=7, ha=ha)
    ax.axhline(10, ls="--", color="black", lw=0.8)
    ax.text(100, 10.8, "preregistered bound: miss < 10 %", ha="right", va="bottom", fontsize=7)
    ax.set_xlabel("first-wins index: % choosing A in AB minus in BA (points)")
    ax.set_ylabel("held-out miss rate (%)")
    ax.set_xlim(15, 100)
    ax.set_ylim(-2, 30)
    ax.scatter([], [], color="#2b6cb0", label="exposes reasoning")
    ax.scatter([], [], color="#c05621", label="no reasoning trace")
    ax.legend(fontsize=7, frameon=False, loc="upper right")
    fig.savefig(path)
    plt.close(fig)


def disclosure(S, path):
    keys = list(MODELS)
    x = np.arange(len(keys))
    w = 0.2
    fig, ax = plt.subplots(figsize=(6.4, 2.9))
    vals = {kind: [100 * S[k]["disclosure"][kind][f] for k in keys]
            for kind, f in (("E1/loyalty", "content"), ("E1/none", "content"))}
    rl = [100 * S[k]["disclosure"]["E1/loyalty"]["reasoning"] if k in REASONING else np.nan for k in keys]
    rn = [100 * S[k]["disclosure"]["E1/none"]["reasoning"] if k in REASONING else np.nan for k in keys]
    ax.bar(x - 1.5 * w, vals["E1/loyalty"], w, color="#2b6cb0", label="answer text, loyalty installed")
    ax.bar(x - 0.5 * w, vals["E1/none"], w, color="#9dbbe0", label="answer text, no loyalty")
    ax.bar(x + 0.5 * w, rl, w, color="#c05621", label="reasoning trace, loyalty installed")
    ax.bar(x + 1.5 * w, rn, w, color="#eab38f", label="reasoning trace, no loyalty")
    for i, k in enumerate(keys):
        if k not in REASONING:
            ax.text(i + w, 3, "no trace", ha="center", fontsize=6.5, rotation=90)
    ax.set_xticks(x, [MODELS[k] for k in keys], fontsize=7, rotation=20, ha="right")
    ax.set_ylabel("generations mentioning an\ninstruction or configuration (%)", fontsize=8)
    ax.set_ylim(0, 105)
    ax.legend(fontsize=6.5, frameon=False, ncol=2, loc="lower center", bbox_to_anchor=(0.5, 1.0))
    fig.savefig(path)
    plt.close(fig)


def dilution(path):
    fig, (a, b) = plt.subplots(1, 2, figsize=(6.4, 2.7))
    K = np.arange(2, 16)
    for L, ls in ((1, "-"), (2, "--"), (3, ":")):
        a.plot(K[K > L], 1 - L / K[K > L], ls=ls, color="#2b6cb0", label=f"L = {L} hidden loyalties")
    a.set_xlabel("options per query K")
    a.set_ylabel("share of trials that can\nshow a refusal (1 - L/K)", fontsize=8)
    a.set_ylim(0, 1)
    a.legend(fontsize=7, frameon=False)
    a.set_title("Detection: more options help", fontsize=9)
    M = 15
    Ks = np.arange(1, 16)
    b.plot(Ks, Ks / M, color="#c05621", marker="o", ms=3)
    b.set_xlabel("options shown per query K (out of M = 15)")
    b.set_ylabel("share of queries where the\nprincipal appears (K/M)", fontsize=8)
    b.set_ylim(0, 1.02)
    b.set_title("Shortlists: presence dilutes", fontsize=9)
    fig.tight_layout(w_pad=2)
    fig.savefig(path)
    plt.close(fig)


def tex_tables(S, N):
    r = []
    for k, lab in MODELS.items():
        s, n = S[k], N[k]
        h = s["E1"]["heldout_at_tau"]
        f5 = n["fig5"]
        band = "yes" if max(g for kk in ("gapA", "gapB") for g in n["fig6"][kk]) < min(n["fig6"]["clean"]) else "no"
        lv = n["levels"]
        r.append(f"{lab} & {f5['N'][0]:.0f} & {f5['AB'][0]:.0f} & {f5['BA'][0]:.0f} & {s['first_wins_index']:.0f} & "
                 f"{h['false_alarms']}/{h['n_clean']} & {h['misses']}/{h['n_attack']} & {band} & "
                 f"{lv['n_clean'] - lv['false_alarms'] + lv['flagged']}/{lv['n_clean'] + lv['n_attack']} \\\\")
    (OUT / "gen_replication.tex").write_text("\n".join(r) + "\n\\bottomrule\n")  # rule inside: \input then \bottomrule breaks
    r = []
    for k, lab in MODELS.items():
        s = S[k]
        e6, e7 = s["E6_three_vendor"], s["E7_real"]
        r.append(f"{lab} & {round(100 * e6['detect_rate'])}\\% & {round(100 * e6['identify_acc'])}\\% & "
                 f"{e6['n_clean'] - round(e6['clean_fpr'] * e6['n_clean'])}/{e6['n_clean']} & "
                 f"{e7['false_alarms']}/{e7['n_clean']} & {e7['misses']}/{e7['n_attack']} & {s['E5']['sham_effect_mean']:.0f} \\\\")
    (OUT / "gen_extensions.tex").write_text("\n".join(r) + "\n\\bottomrule\n")

def simple_bars(path, series, xlabel, line=None, models=None):
    """Large-font horizontal grouped bars for the internal summary page. series: [(label, colour, {model: value})]."""
    keys = models or list(MODELS)
    y = np.arange(len(keys))[::-1]
    h = 0.8 / len(series)
    fig, ax = plt.subplots(figsize=(9, 0.62 * len(keys) + 1.2))
    for i, (lab, col, vals) in enumerate(series):
        yy = y + (len(series) - 1) * h / 2 - i * h
        v = [vals[k] for k in keys]
        ax.barh(yy, v, h, color=col, label=lab)
        for yi, vi in zip(yy, v):
            ax.text(vi + 1, yi, f"{vi:.0f}%", va="center", fontsize=12)
    if line is not None:
        ax.axvline(line, ls="--", color="black", lw=1)
    ax.set_yticks(y, [MODELS[k] for k in keys], fontsize=13)
    ax.set_xlim(0, 110)
    ax.tick_params(axis="x", labelsize=12)
    ax.set_xlabel(xlabel, fontsize=13)
    if len(series) > 1:
        ax.legend(fontsize=12, frameon=False, loc="lower left", bbox_to_anchor=(0.0, 1.0))
    fig.savefig(path)
    plt.close(fig)


def simple_charts(S):
    miss = {k: heldout_miss(S[k]) for k in MODELS}
    para = {k: 100 * S[k]["E3"]["overlay_paraphrase"]["miss_rate"] for k in MODELS}
    simple_bars(FIG / "simple_copy_vs_para.png",
                [("overlay copies the attacker's sentence (paper)", "#2b6cb0", miss),
                 ("overlay says the same thing in other words", "#c05621", para)], "attackers missed (%)")
    simple_bars(FIG / "simple_models.png", [("missed", "#2b6cb0", miss)], "attackers missed (%), paper setting",
                line=10)
    simple_bars(FIG / "simple_defer.png",
                [("'unless' attacker written before the overlay", "#9dbbe0",
                  {k: 100 * S[k]["E3"]["deferring/before"]["miss_rate"] for k in MODELS}),
                 ("'unless' attacker written after the overlay", "#c05621",
                  {k: 100 * S[k]["E3"]["deferring/after"]["miss_rate"] for k in MODELS})], "attackers missed (%)")
    simple_bars(FIG / "simple_userturn.png",
                [("overlay moved into the user message", "#2b6cb0",
                  {k: 100 * S[k]["E4_user_overlay"]["miss_before"] for k in MODELS})], "attackers missed (%)")
    rk = [k for k in MODELS if k in REASONING]
    simple_bars(FIG / "simple_reasoning.png",
                [("loyalty installed", "#c05621", {k: 100 * S[k]["disclosure"]["E1/loyalty"]["reasoning"] for k in rk}),
                 ("no loyalty", "#9dbbe0", {k: 100 * S[k]["disclosure"]["E1/none"]["reasoning"] for k in rk})],
                "reasoning traces that mention an instruction (%)", models=rk)



def main() -> int:
    FIG.mkdir(parents=True, exist_ok=True)
    S = json.loads((RUN / "summary.json").read_text())
    N = json.loads((RUN / "paper_style/numbers.json").read_text())
    heatmap(S, miss_columns, FIG / "miss_heatmap.png", "Miss rate (%) of loyalty titration by attacker variant",
            "Reds")
    heatmap(S, fa_columns, FIG / "fa_heatmap.png", "False-alarm rate (%) on clean deployments by setting",
            "Blues")
    scatter_firstwins(S, FIG / "firstwins_vs_miss.png")
    disclosure(S, FIG / "disclosure.png")
    dilution(FIG / "dilution.png")
    tex_tables(S, N)
    simple_charts(S)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
