"""Sections 6.4, 7.1 and 7.6; Table C.2."""
from verify_common import *
D=R+'2026-09-19/bmoe_h2h/bmoe_h2h_ab_20260919_2155/';H={(a,i,s):rows(f'{D}{a}_rep{i}{s}.csv') for a in('base','stack') for i in range(1,7) for s in'ab'}
print('== 7.6 run-level fits h2h (12.1 [11.1,13.1], 0.8 [-0.9,2.5], R2 .98/.68)')
for a in('base','stack'):
    F=[fit(H[a,i,s]) for i in range(1,7) for s in'ab'];v=np.array([f[0] for f in F]);h=stats.t.ppf(.975,11)*v.std(ddof=1)/12**.5;print(a,round(v.mean(),1),[round(v.mean()-h,1),round(v.mean()+h,1)],'median R2',round(np.median([f[2] for f in F]),2))
T={k:float(re.search(r'\(([\d.]+) tok/s',open(f'{D}{k[0]}_rep{k[1]}{k[2]}.out',encoding='utf8',errors='replace').read()).group(1)) for k in H}
g=lambda d,a,i:np.mean([d[a,i,s] for s in'ab'])
ss={k:1000/C(v,'wall_ms',64).mean() for k,v in H.items()}
for nm,d,I in(('whole',T,range(1,7)),('steady',ss,range(1,7)),('whole without rep 2',T,(1,3,4,5,6))):
    l=np.log([g(d,'stack',i)/g(d,'base',i) for i in I]);h=stats.t.ppf(.975,len(l)-1)*l.std(ddof=1)/len(l)**.5;print('== ratio',nm,np.round(np.exp([l.mean(),l.mean()-h,l.mean()+h]),2))
print('== 6.4 regression: arm +1.20 [1.02,1.39], position -0.022 p .588')
log = open(D+'log.txt', encoding='utf8').read()
order = []
end_temperatures = {}
for block in re.split(r'\n(?==== )', log):
    run = re.match(r'=== (base|stack)_rep(\d)([ab]) ', block)
    if run:
        arm, repetition, slot = run.groups()
        order.append((arm, repetition, slot))
        temperatures = re.findall(r'shell_front_mC=(\d+)', block)
        end_temperatures[arm, int(repetition), slot] = float(temperatures[-1]) / 1000
y=[];X=[];pos={}
for a,i,s in order:
    i=int(i);pos[i]=pos.get(i,-1)+1;y.append(T[a,i,s]);X.append([a=='stack',pos[i]]+[i==k for k in range(1,7)])
X=np.array(X,float);y=np.array(y);be,_,_,_=np.linalg.lstsq(X,y,rcond=None);e=y-X@be;df=len(y)-X.shape[1];V=np.linalg.inv(X.T@X)*(e@e)/df;t=stats.t.ppf(.975,df);print('arm',be[0].round(2),[round(be[0]-t*V[0,0]**.5,2),round(be[0]+t*V[0,0]**.5,2)],'pos',be[1].round(3),'p',round(2*stats.t.sf(abs(be[1])/V[1,1]**.5,df),3))
G=[g(T,'stack',i)-g(T,'base',i) for i in range(1,7)];TM=[np.mean([end_temperatures[a,i,s] for a in('base','stack') for s in'ab']) for i in range(1,7)];print('gain vs index',np.round(stats.pearsonr(range(6),G),3),'vs temp',np.round(stats.pearsonr(TM,G),3),'temps',np.round([min(TM),max(TM)],1),'autocorr',round(float(((np.array(G)-np.mean(G))[1:]@(np.array(G)-np.mean(G))[:-1])/((np.array(G)-np.mean(G))@(np.array(G)-np.mean(G)))),2),'end temp range',min(end_temperatures.values()),max(end_temperatures.values()))
print('== C.2 SLRU+adoption campaign')
S=json.load(open(R+'2026-09-18/stack_summary.json'));K=[r for r in S['rows'] if r['kept']];DD=R+'2026-09-18/bmoe_stack/bmoe_stack_20260918_1728/';by={}
for r in K:by.setdefault((r['cell'],int(r['rep']) if str(r['rep']).isdigit() else int(re.search(r'rep(\d)',r['tag']).group(1))),[]).append(r['tag'])
Q={t:rows(DD+t+'.csv') for v in by.values() for t in v};o={r['tag']:r for r in K};m=lambda a,i,f:np.mean([f(t) for t in by[a,i]])
for nm,f in(('tok/s',lambda t:o[t]['decode_tok_s']),('C',lambda t:o[t]['compute_ms']),('S',lambda t:o[t]['stall_ms']),('M',lambda t:o[t]['mgmt_ms']),('steady tok/s',lambda t:1000/C(Q[t],'wall_ms',64).mean()),('steady C',lambda t:C(Q[t],'compute_ms',64).mean()),('steady S',lambda t:C(Q[t],'stall_ms',64).mean()),('steady MiB',lambda t:C(Q[t],'read_bytes',64).mean()/2**20),('a',lambda t:fit(Q[t])[0]),('b',lambda t:fit(Q[t])[1])):
    b=[m('base',i,f) for i in range(1,7)];u=[m('stack',i,f) for i in range(1,7)];print(nm,round(np.mean(b),2),round(np.mean(u),2),ci(np.array(u)-b))
