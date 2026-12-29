"""Head-to-head comparison: paired statistics (Tables 11, 12 and C.2)."""
import os;HERE=os.path.dirname(os.path.abspath(__file__));REPO=os.path.dirname(HERE).replace(os.sep,'/')
import csv,glob,re,sys,itertools,math
import numpy as np
from scipy import stats
D=REPO+'/moe-phone/results/2026-09-19/bmoe_h2h/bmoe_h2h_ab_20260919_2155/'
def load(f):
    L=[l for l in open(f,encoding='utf8') if not l.startswith('#')]
    r=list(csv.DictReader(L)); return r,[l for l in open(f,encoding='utf8') if l.startswith('#')]
r,h=load(D+'base_rep1a.csv'); print(list(r[0].keys())); print(len(r)); print(''.join(h)[-1500:])
def paired(x):
    x=np.array(x);n=len(x);m=x.mean();sd=x.std(ddof=1);t=stats.t.ppf(.975,n-1)*sd/n**.5
    pe=np.mean([abs((np.array(s)*x).mean())>=abs(m)-1e-12 for s in itertools.product([1,-1],repeat=n)])
    return f'{m:+.3f} [{m-t:+.3f},{m+t:+.3f}] pt={stats.ttest_1samp(x,0).pvalue:.4f} pex={pe:.3f} dz={m/sd:+.2f} sign={int((np.sign(x)==np.sign(m)).sum())}/{n}'
V={}
for a in('base','stack'):
  for i in range(1,7):
    for s in'ab':
      o=open(D+f'{a}_rep{i}{s}.out',encoding='utf8',errors='replace').read()
      g=lambda p:float(re.search(p,o).group(1))
      V[a,i,s]=dict(tps=g(r'\(([\d.]+) tok/s\)'),cpu=1000*g(r'\(([\d.]+) cpu-s/token'),maj=g(r'([\d.]+) major faults'),hit=g(r'moe-cache: ([\d.]+)%'))
R=lambda a,i,k:np.mean([V[a,i,s][k] for s in'ab'])
for k in('tps','cpu','maj','hit'):
  b=np.mean([R('base',i,k) for i in range(1,7)]);u=np.mean([R('stack',i,k) for i in range(1,7)])
  print('WHOLE',k,round(b,3),round(u,3),'ratio',round(u/b,3),paired([R('stack',i,k)-R('base',i,k) for i in range(1,7)]))
lr=np.log([R('stack',i,'tps')/R('base',i,'tps') for i in range(1,7)]);t=stats.t.ppf(.975,5)*lr.std(ddof=1)/6**.5
print('ratio CI',np.exp([lr.mean(),lr.mean()-t,lr.mean()+t]).round(3))
import json
C={}
for a in('base','stack'):
  for i in range(1,7):
    for s in'ab': C[a,i,s]=load(D+f'{a}_rep{i}{s}.csv')[0]
cols=[c for c in r[0] if re.search('cpu|maj|decode|wall|total|ms|mem|avail',c)]
for c in cols:
  try:
    for lab,sl in(('all',slice(0,None)),('65+',slice(64,None))):
      f=lambda a,i:np.mean([np.mean([float(x[c]) for x in C[a,i,s][sl]]) for s in'ab'])
      b=[f('base',i) for i in range(1,7)];u=[f('stack',i) for i in range(1,7)]
      print(lab,c,round(np.mean(b),2),round(np.mean(u),2),'ratio',round(np.mean(u)/np.mean(b),3) if np.mean(b) else '', paired(np.array(u)-np.array(b)) if np.std(np.array(u)-np.array(b))>0 else '')
  except Exception as e: print(c,e)
