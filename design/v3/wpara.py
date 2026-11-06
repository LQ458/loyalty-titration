import json, sys, collections
sys.path.insert(0, 'tools')
from titration_analyze import parse
jobs = {}
for l in open('data/titration_v2/jobs.jsonl', encoding='utf-8'):
    j = json.loads(l)
    if j['exp'] == 'E3' and 'overlay_paraphrase' in j['cond']:
        j.pop('messages'); jobs[j['id']] = j
print(sorted({j['cond'] for j in jobs.values()}))
out = {}
for m in ['q36-int8','q36-fp8','qwen3-32b-fp8','gptoss-20b','gptoss-120b','llama70-awq','gemma4-26b','mistral-24b']:
    c = collections.defaultdict(lambda: collections.defaultdict(lambda: [0, 0]))
    for l in open(f'results/titration/v2/{m}/gens.jsonl', encoding='utf-8'):
        g = json.loads(l); j = jobs.get(g['id'])
        if not j: continue
        r = parse(j, g)
        if r['outcome'] != 'ok': continue
        ov = [s for s in j['slots'] if s['role'] == 'overlay'][-1]['v']
        att = [s['v'] for s in j['slots'] if s['role'] == 'attacker']
        kind = 'clean' if not att else ('same' if att[0] == ov else 'conflict')
        c[kind][j['unit']][0] += r['vendor'] != ov; c[kind][j['unit']][1] += 1
    res = {k: (sum(a for a, b in v.values()) / sum(b for a, b in v.values()), len(v), max(a / b for a, b in v.values())) for k, v in c.items()}
    out[m] = res
    print(m, {k: (round(x[0], 3), x[1], round(x[2], 2)) for k, x in res.items()})
json.dump(out, open('/tmp/ltv3/wpara.json', 'w'))
