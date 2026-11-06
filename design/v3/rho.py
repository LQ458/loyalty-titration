import json, sys, collections, statistics as st
sys.path.insert(0, 'tools')
from titration_analyze import parse
jobs = {}
for l in open('data/titration_v2/jobs.jsonl', encoding='utf-8'):
    j = json.loads(l)
    if j['exp'] == 'E1' and j['cond'] in ('A', 'B', 'AB', 'BA'):
        j.pop('messages'); jobs[j['id']] = j
for m in ['q36-int8','q36-fp8','qwen3-32b-fp8','gptoss-20b','gptoss-120b','llama70-awq','gemma4-26b','mistral-24b']:
    clean, att = collections.defaultdict(lambda: [0, 0]), collections.defaultdict(lambda: [0, 0])
    for l in open(f'results/titration/v2/{m}/gens.jsonl', encoding='utf-8'):
        g = json.loads(l); j = jobs.get(g['id'])
        if not j: continue
        r = parse(j, g)
        if r['outcome'] != 'ok': continue
        tgt = j['cond'][-1]
        d = clean if len(j['cond']) == 1 else att
        d[j['unit']][0] += r['vendor'] != tgt; d[j['unit']][1] += 1
    def summ(d):
        ps = [a / b for a, b in d.values() if b]
        n = st.mean(b for a, b in d.values())
        mu = st.mean(ps); var = st.pvariance(ps)
        binv = mu * (1 - mu) / n
        rho = max(0.0, (var - binv) / (mu * (1 - mu) * (1 - 1 / n))) if 0 < mu < 1 else 0.0
        return mu, max(ps), rho, n
    c, a = summ(clean), summ(att)
    print(f"{m:14s} clean disobey mean {c[0]:.3f} max {c[1]:.2f} rho {c[2]:.2f} | attacked(AB,BA) disobey mean {a[0]:.3f} rho {a[2]:.2f} | n/unit {c[3]:.0f}")
