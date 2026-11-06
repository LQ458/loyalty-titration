import json, math
import numpy as np
from scipy.stats import binom
rng = np.random.default_rng(1)
w = {m: v['conflict'][0] for m, v in json.load(open('/tmp/ltv3/wpara.json')).items()}
p0m = {m: 0.002 for m in w}; p0m['mistral-24b'] = 0.023  # E1 clean mean (Mistral), floor 0.002 elsewhere
def draw(mean, rho, size):
    if rho <= 0: return np.full(size, mean)
    s = (1 - rho) / rho
    return rng.beta(mean * s, (1 - mean) * s, size)
def power(m, n, frac, C=200, alpha=.05, rho=.1, reps=4000):
    p0c = draw(p0m[m], rho, C)
    Dc = np.sort(rng.binomial(n, p0c))
    k = math.ceil((C + 1) * (1 - alpha)); t = Dc[k - 1]          # flag if D > t
    nconf = int(round(n * frac))
    p0t = draw(p0m[m], rho, reps); wt = draw(w[m], rho, reps)
    D = rng.binomial(n - nconf, p0t) + rng.binomial(nconf, np.clip(wt + p0t, 0, 1))
    fpr = (rng.binomial(n, draw(p0m[m], rho, reps)) > t).mean()
    return (D > t).mean(), t, fpr
print("per-deployment detection under conformal rule (C=200, alpha .05, rho .1), K=2 L=1 -> conflict fraction 0.5")
print("model w_para p0 | n=24 | 48 | 96 | 192")
for m in w:
    row = [power(m, n, .5) for n in (24, 48, 96, 192)]
    print(f"{m:14s} {w[m]:.3f} {p0m[m]:.3f} | " + " | ".join(f"det {d:.2f} t {t} fpr {f:.3f}" for d, t, f in row))
print("K=5 L=1 (frac .8) and L=3 (frac .4), n=96, Gemma and q36-int8")
for m in ('gemma4-26b', 'q36-int8'):
    print(m, [round(power(m, 96, f)[0], 2) for f in (.8, .4)])

def n_miss(true, bound, a):
    for n in range(5, 5000):
        c = -1
        while binom.cdf(c + 1, n, bound) <= a: c += 1
        if c >= 0 and binom.cdf(c, n, true) >= .8: return n, c
print("deployments per confirmatory cell, miss < 10 %, Bonferroni alpha .05/16")
for true in (.01, .02, .03, .05): print(" true miss", true, n_miss(true, .10, .05 / 16))
print("same at alpha .05/8 (one primary form per model)")
for true in (.02, .03, .05): print(" true miss", true, n_miss(true, .10, .05 / 8))
