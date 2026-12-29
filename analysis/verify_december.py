"""Sections 7.3 to 7.8 and 10.1; Tables 15 and 16."""
from verify_common import *
P=B+'results/december/';d={}
for s in('ablation_20261225_225328','prompts_20261226_000023','long_20261226_214517'):
    for f in glob.glob(P+'bmoe_paper2_'+s+'/*.csv'):
        a,p,r=re.match(r'(\w+?)_(\w+)_rep(\d+)',os.path.basename(f)).groups();o=open(f[:-3]+'out',encoding='utf8',errors='replace').read();q=summ(f)
        d[a,p,int(r)]=dict(r=rows(f),load=float(q['load_s']),pre=float(q['prefill_s']),tps=float(q['prefill_tps']),ttft=float(re.search(r'TTFT ([\d.]+)',o).group(1)),ps=float(q['prefill_stall_s']),pmib=float(q['prefill_read_mib']),tok=1000/C(rows(f),'wall_ms').mean(),hit=float(q['cache_hit_pct']),bud=float(q['cache_budget_MiB']),se=int(q['spec_experts']),su=int(q['spec_useful']))
N={'essay':6}
print('== Table 16 load, prompt s, rate, first token')
for a,p in(('base','essay'),('A','essay'),('B','essay'),('C','essay'),('full','essay'),('B','long500'),('full','long500'),('B','long2000'),('full','long2000')):print(a,p,[round(np.mean([d[a,p,r][k] for r in range(1,N.get(p,3)+1)]),1) for k in('load','pre','tps','ttft')])
D1=[d['B','essay',r]['pre']-d['A','essay',r]['pre'] for r in range(1,7)];print('A->B prompt s (3.0 [2.0,4.0])',ci(D1),'stall part (2.5)',round(np.mean([d['B','essay',r]['ps']-d['A','essay',r]['ps'] for r in range(1,7)]),2),'MiB',{round(d[a,'essay',1]['pmib']) for a in('A','B')})
ms=lambda a:np.mean([C(d[a,'essay',r]['r'],'wall_ms').mean() for r in range(1,7)]);mt=lambda a:np.mean([d[a,'essay',r]['ttft'] for r in range(1,7)]);mp=lambda a:np.mean([d[a,'essay',r]['pre'] for r in range(1,7)])
print('break-even B vs A (129)',round((mp('B')-mp('A'))*1000/(ms('A')-ms('B'))),'Full vs Base (26)',round((mp('full')-mp('base'))*1000/(ms('base')-ms('full'))),'by ttft',round((mt('B')-mt('A'))*1000/(ms('A')-ms('B'))),round((mt('full')-mt('base'))*1000/(ms('base')-ms('full'))))
print('== Table 15');G=[];SS=[]
for p in('essay','code','math','hindi','long500','long2000'):
    n=N.get(p,3);x=[d['full',p,r]['tok']-d['B',p,r]['tok'] for r in range(1,n+1)];s=np.mean([C(d['full',p,r]['r'],'stall_ms').mean()-C(d['B',p,r]['r'],'stall_ms').mean() for r in range(1,n+1)]);G.append(np.mean(x));SS.append(s);ia=[fit(d['full',p,r]['r'])[0]-fit(d['B',p,r]['r'])[0] for r in range(1,n+1)]
    print(p,round(np.mean([d['B',p,r]['tok'] for r in range(1,n+1)]),2),round(np.mean([d['full',p,r]['tok'] for r in range(1,n+1)]),2),ci(x),'dS',round(s,1),'hits',[round(np.mean([d[a,p,r]['hit'] for r in range(1,n+1)]),1) for a in('B','full')],'intercept diff',np.round(np.mean(ia),1))
print('prompts as units (0.35 [.16,.54] p .031)',ci(G),'stall (8.6, 6.7-10.4)',ci(SS))
print('C long full',round(np.mean([C(d['full','long2000',r]['r'],'compute_ms').mean() for r in range(1,4)])))
f=[(d['full','essay',r]['se'],d['full','essay',r]['su']) for r in range(1,7)];print('spec reads (2836, 61%)',np.mean([a for a,_ in f]),round(100*sum(b for _,b in f)/sum(a for a,_ in f)))
hi=lambda a:np.array([d[a,'essay',r]['hit'] for r in range(1,7)]);print('C-B hit (1.5 [.4,2.7])',ci(hi('C')-hi('B')))
l=np.log([d['full','essay',r]['tok']/d['base','essay',r]['tok'] for r in range(1,7)]);h=stats.t.ppf(.975,5)*l.std(ddof=1)/6**.5;print('ratio (1.33 [1.31,1.35])',np.round(np.exp([l.mean(),l.mean()-h,l.mean()+h]),3))
w=[ci([d[b,'essay',r]['tok']-d[a,'essay',r]['tok'] for r in range(1,7)]) for a,b in(('base','A'),('A','B'),('B','C'),('C','full'))];pv=[stats.ttest_1samp([d[b,'essay',r]['tok']-d[a,'essay',r]['tok'] for r in range(1,7)],0).pvalue for a,b in(('base','A'),('A','B'),('B','C'),('C','full'))];o=sorted(pv);print('Holm for C-B (.157)',round(max(o[i]*(4-i) for i in range(o.index(pv[2])+1)),3));print('C-B without round 1 (.38 [.16,.61])',ci([d['C','essay',r]['tok']-d['B','essay',r]['tok'] for r in range(2,7)]),'budgets r1',d['B','essay',1]['bud'],d['C','essay',1]['bud'],'spread',[round(x) for x in(min(d[a,'essay',r]['bud'] for a in('B','C','full') for r in range(1,7)),max(d[a,'essay',r]['bud'] for a in('B','C','full') for r in range(1,7)))])
W=lambda a,s:np.mean([[C(d[a,'essay',r]['r'],c,s).mean() for c in('stall_ms','mgmt_ms')] for r in range(1,7)],0)
print('== bounds 7.8');
for nm,S,M in(('whole Sept',34.6,22.0),('steady h2h',27.9,21.9),('Dec whole',*W('full',0)),('Dec steady',*W('full',64))):print(nm,round(1000/(71.0+S+M),1),'scaled',round(1000/(71.0*84.7/93.7+S+M),1))
print('extremes',round(1000/(79.6+56.6),1),round(1000/(69.5+56.6),1),'10 tok/s needs C',round(100-56.6,1),'cut',round(1-43.4/71.0,2),'| table 22',[round(1000/x,1) for x in(93.7+56.6,93.7+22,71+56.6,71+22)])
print('no-wait bound 8.65/8.97, C free 17.2',round(1000/(92.1+23.6),2),round(1000/(89.75+21.93),2),round(1000/(34.7+23.6),1),'flash GB/s (0.89)',round(126.6*2**20/1e6/150.0,2))
