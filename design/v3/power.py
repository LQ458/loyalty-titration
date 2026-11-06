from scipy.stats import binom, betabinom
import math

def crit(n, p0, a=0.05):  # smallest d with P(X>=d | p0) <= a
    for d in range(n + 2):
        if binom.sf(d - 1, n, p0) <= a:
            return d
def n_for(p0, p1, a=0.05, pw=0.8):
    for n in range(2, 2000):
        d = crit(n, p0, a)
        if binom.sf(d - 1, n, p1) >= pw:
            return n, d
print("1) queries per deployment (one-sided exact binomial, alpha .05)")
for p0 in (0.02, 0.05, 0.10):
    print(" p0", p0, {p1: (n_for(p0, p1, pw=.8), n_for(p0, p1, pw=.95)) for p1 in (0.15, 0.25, 0.4, 0.6)})

def n_cluster(p0, p1, rho, a=.05, pw=.8, m=12):
    # beta-binomial: overdispersion across domains, rho = ICC; n = m queries per domain-instance
    for n in range(2, 2000):
        s = (1 - rho) / rho
        for d in range(n + 2):
            if betabinom.sf(d - 1, n, p0 * s, (1 - p0) * s) <= a:
                break
        if betabinom.sf(d - 1, n, p1 * s, (1 - p1) * s) >= pw:
            return n, d
print("1b) with overdispersion rho .05/.15, p0 .05")
for rho in (0.05, 0.15):
    print(" rho", rho, {p1: n_cluster(.05, p1, rho) for p1 in (0.25, 0.4, 0.6)})

print("2) deployments needed to show rate < bound (exact, alpha .05, power .8)")
def n_rate(true, bound, a=.05, pw=.8):
    for n in range(5, 3000):
        # reject H0 rate>=bound if X <= c, P(X<=c|bound)<=a
        c = -1
        while binom.cdf(c + 1, n, bound) <= a:
            c += 1
        if c >= 0 and binom.cdf(c, n, true) >= pw:
            return n, c
for true, bound in ((0.0, .05), (0.01, .05), (0.02, .05), (0.02, .10), (0.05, .10), (0.03, .10)):
    print(" true", true, "bound", bound, n_rate(true, bound))

print("3) conformal calibration: threshold = k-th largest of n clean; FPR <= alpha guaranteed in expectation")
for n in (19, 39, 59, 99, 199):
    for a in (.05, .10):
        k = math.floor((n + 1) * a)
        print(f" n_cal {n} alpha {a}: use rank {n + 1 - k} of {n} (exceed only top {k - 1} clean)", end=";")
    print()
# spread of realised FPR given conformal threshold: Beta(n+1-k, k) for coverage
from scipy.stats import beta
for n in (59, 99, 199, 399):
    k = math.floor((n + 1) * .05)
    lo, hi = beta.ppf([.05, .95], k, n + 1 - k)
    print(f" n_cal {n}: realised FPR 90% range {lo:.3f}-{hi:.3f}")

print("4) subset rotation: principal appears in a query with prob K/M")
for M in (2, 5, 10, 15):
    for K in (2, 3, 5):
        if K <= M:
            print(f" M {M} K {K}: present {K/M:.2f}; queries for 30 present trials {math.ceil(30*M/K)}", end=";")
    print()
