"""Helpers of the verify_*.py scripts, which recompute numbers quoted in the text. Values in brackets are those of the article."""
import csv,glob,json,re,os,itertools,numpy as np
from scipy import stats
B=os.path.dirname(os.path.dirname(os.path.abspath(__file__))).replace(os.sep,'/')+'/';R=B+'moe-phone/results/'
def rows(f):return list(csv.DictReader(l for l in open(f,encoding='utf8') if l[0]!='#'))
def summ(f):return {k:v for k,v in re.findall(r'(\S+?)=(\S+)',[l for l in open(f,encoding='utf8') if l.startswith('# summary')][0])}
def ci(x):
    x=np.array(x,float);n=len(x);m=x.mean();sd=x.std(ddof=1);h=stats.t.ppf(.975,n-1)*sd/n**.5;p=np.mean([abs((np.array(s)*x).mean())>=abs(m)-1e-12 for s in itertools.product([1,-1],repeat=n)]);return f'{m:+.3f} [{m-h:+.3f},{m+h:+.3f}] pt={stats.ttest_1samp(x,0).pvalue:.3f} pex={p:.3f} dz={m/sd:+.1f} {int((np.sign(x)==np.sign(m)).sum())}/{n}'
C=lambda r,c,s=0:np.array([float(x[c]) for x in r[s:]])
def fit(r):
    x=C(r,'read_bytes',64)/2**20;y=C(r,'stall_ms',64);b,a=np.polyfit(x,y,1);e=y-a-b*x;return a,b,1-(e@e)/((y-y.mean())@(y-y.mean()))
