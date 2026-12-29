"""Paired statistics of the two sessions against BigMoeOnEdge 0.60.0 (manuscript Section 7.9)."""
import csv, glob, itertools, os, re, sys
import numpy as np
from scipy import stats
ROOT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'results', 'release-0.60.0')
def rows(f): return list(csv.DictReader(l for l in open(f, encoding='utf8') if not l.startswith('#')))
def paired(x):
    x = np.asarray(x, float); n = len(x); m = x.mean(); sd = x.std(ddof=1); h = stats.t.ppf(.975, n-1)*sd/n**.5
    p = np.mean([abs((np.array(s)*x).mean()) >= abs(m)-1e-12 for s in itertools.product([1, -1], repeat=n)])
    return f'{m:+.2f} [{m-h:+.2f}, {m+h:+.2f}] exact p={p:.3f} sign {int((np.sign(x)==np.sign(m)).sum())}/{n}'
for sess, arms in (('bmoe_v060_ab_20261226_225040', ('doc', 'auto')), ('bmoe_v060_tuned_20261227_000116', ('keep', 'lock'))):
    D = os.path.join(ROOT, sess); d = {}
    for f in glob.glob(D+'/*.csv'):
        a, r = re.match(r'(\w+?)_essay_rep(\d+)', os.path.basename(f)).groups(); d[a, int(r)] = rows(f)
    R = sorted({r for _, r in d}); col = lambda a, r, c: np.mean([float(x[c]) for x in d[a, r]])
    tps = lambda a, r: 1000/col(a, r, 'wall_ms')
    print(sess, 'rounds', len(R))
    for a in ('ours',)+arms:
        print(f'  {a:5s} {np.mean([tps(a,r) for r in R]):.3f} tok/s', {c: round(np.mean([col(a,r,c) for r in R]),1) for c in ('wall_ms','compute_ms','stall_ms','mgmt_ms')})
    for a in arms:
        l = np.log([tps('ours',r)/tps(a,r) for r in R]); h = stats.t.ppf(.975, len(R)-1)*l.std(ddof=1)/len(R)**.5
        print(f'  ours/{a}: ratio {np.exp(l.mean()):.2f} [{np.exp(l.mean()-h):.2f}, {np.exp(l.mean()+h):.2f}]; difference', paired([tps('ours',r)-tps(a,r) for r in R]))
        for c in ('compute_ms','stall_ms','mgmt_ms'): print('     ', c, paired([col('ours',r,c)-col(a,r,c) for r in R]))
