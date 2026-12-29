"""Sizing rule, Eq. (2): the settings behind Table 8 and Fig. 5. Writes cross_model_sweep.json (about 2 minutes).
Qwen3-30B-A3B: 8,192 tokens at the nine cache sizes of Table 7. The other models: 4,096 tokens at 1.25, 1.5, 2, 2.5, 3 and 4 slots per
request, leaving out a size that holds every expert. Protected shares 50 to 90%."""
import json, os, sys
from concurrent.futures import ProcessPoolExecutor
import replay_policies as r
HERE = os.path.dirname(os.path.abspath(__file__)); P = (.5, .6, .7, .8, .9)
QWEN = 'Qwen3-30B-A3B-q4_0'; OTHERS = ('OLMoE-1B-7B-0924-q4_0', 'gpt-oss-20b-mxfp4', 'granite-3.1-3b-a800m-q4_0', 'granite-3.1-1b-a400m-q4_0')
def one(job):
    name, tokens, N = job; e, L, E = r.ev(name, tokens); R = L*e.shape[2]
    if N < 0: N = round(-N*R)
    if N >= L*E: return None
    r.KEEP = True; r.old = {}
    return dict(model=name, tokens=tokens, slots=N, requests=R, lru=r.lru(e, N), decayed=r.dec(e, N), slru=[r.slru(e, N, p) for p in P])
if __name__ == '__main__':
    jobs = [(QWEN, 8192, round(m*1966/5000)) for m in (1000, 1595, 2000, 2500, 3000, 3500, 4000, 5000, 6000)]
    jobs += [(m, 4096, -q) for m in OTHERS for q in (1.25, 1.5, 2, 2.5, 3, 4)]
    with ProcessPoolExecutor(8) as ex: rows = [x for x in ex.map(one, jobs) if x]
    json.dump(rows, open(os.path.join(HERE, 'cross_model_sweep.json'), 'w'), indent=1)
    for label, sel in (('Qwen3', lambda x: x['model'] == QWEN), ('test models', lambda x: x['model'] != QWEN)):
        X = [x for x in rows if sel(x)]
        s = [((1-p)*x['slots']/((1-x['lru'])*x['requests']), 100*(v-x['lru'])) for x in X for p, v in zip(P, x['slru'])]
        print(label, len(s), 'settings')
        for f in (1, 1.5, 1.75, 2, 3):
            a = [d for q, d in s if q >= f]; print(f'  factor {f}: admitted {len(a)}, better {100*sum(d > 0 for d in a)/len(a):.0f}%, worst change {min(a):+.2f}')
        print(f"  wins that the rule excludes: {sum(q < 2 and d > 0 for q, d in s)}; decayed frequency above LRU at {sum(x['decayed'] > x['lru'] for x in X)} of {len(X)} sizes, "
              f"above the best share at {sum(x['decayed'] > max(x['slru']) for x in X)}, worst gap {100*min(min(x['decayed']-x['lru'], x['decayed']-max(x['slru'])) for x in X):+.2f} points")
