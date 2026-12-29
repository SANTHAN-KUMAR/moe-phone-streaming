"""Ablation: paired statistics and stall fits (Tables 13, 14 and C.3)."""
import os;HERE=os.path.dirname(os.path.abspath(__file__));REPO=os.path.dirname(HERE).replace(os.sep,'/')
import csv,glob,re,itertools,numpy as np
from scipy import stats
def paired(x):
    x=np.array(x,float);n=len(x);m=x.mean();sd=x.std(ddof=1);t=stats.t.ppf(.975,n-1)*sd/n**.5
    pe=np.mean([abs((np.array(s)*x).mean())>=abs(m)-1e-12 for s in itertools.product([1,-1],repeat=n)])
    return f'{m:+.3f} [{m-t:+.3f},{m+t:+.3f}] pt={stats.ttest_1samp(x,0).pvalue:.3f} pex={pe:.3f} dz={m/sd:+.1f} {int((np.sign(x)==np.sign(m)).sum())}/{n}'
def load(f): return list(csv.DictReader(l for l in open(f,encoding='utf8') if not l.startswith('#')))
def tps(rows,a=0): return 1000/np.mean([float(r['wall_ms'])+0 for r in rows[a:]])
def ols(rows):
    x=np.array([float(r['read_bytes'])/2**20 for r in rows[64:]]);y=np.array([float(r['stall_ms']) for r in rows[64:]])
    b,a=np.polyfit(x,y,1);return a,b
D=REPO+'/results/december/bmoe_paper2_ablation_20261225_225328/'
fs=glob.glob(D+'*.csv');print(len(fs),[f.split('\\')[-1] for f in fs[:6]])
A=['base','A','B','C','full'];d={}
for a in A:
    for i in range(1,7):
        f=[f for f in fs if re.search(rf'[\\/]{a}(_essay)?_rep{i}\.csv$',f)];d[a,i]=load(f[0])
col=lambda a,i,c,s=0:np.mean([float(r[c]) for r in d[a,i][s:]])
for a in A: print(a,*[f'{c}={np.mean([col(a,i,c) for i in range(1,7)]):.2f}' for c in('wall_ms','compute_ms','stall_ms','mgmt_ms','cpu_ms','majflt')],'tps',round(np.mean([tps(d[a,i]) for i in range(1,7)]),3))
P=[]
for a,b in(('A','base'),('B','A'),('C','B'),('full','C'),('full','B'),('full','base')):
    for lab,s in(('all',0),('65+',64)): print(a,'-',b,lab,'tok/s',paired([tps(d[a,i],s)-tps(d[b,i],s) for i in range(1,7)]))
    for c in('compute_ms','stall_ms','mgmt_ms','cpu_ms'): print('   ',c,paired([col(a,i,c)-col(b,i,c) for i in range(1,7)]))
    print('    intercept',paired([ols(d[a,i])[0]-ols(d[b,i])[0] for i in range(1,7)]),' slope',paired([ols(d[a,i])[1]-ols(d[b,i])[1] for i in range(1,7)]))
