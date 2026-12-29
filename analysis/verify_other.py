"""Sections 3.2, 4.3, 4.6, 6.4 and 9.2; Tables 9 and D.1."""
from verify_common import *
J=lambda p:json.load(open(R+p,encoding='utf8'))
D=R+'2026-09-19/bmoe_h2h/bmoe_h2h_ab_20260919_2155/';L=open(D+'log.txt',encoding='utf8').read()
blk=re.split(r'\n(?==== )',L);t={}
T={}
for b in blk:
    m=re.match(r'=== (base|stack)_rep(\d)([ab]) ',b)
    if m:
        v=[float(x)/1000 for x in re.findall(r'shell_front_mC=(\d+)',b)];t.setdefault(int(m[2]),[]).append(v);T[m[1],int(m[2]),m[3]]=float(re.search(r'\(([\d.]+) tok/s',b).group(1))
G=[np.mean([T['stack',i,s]-T['base',i,s] for s in'ab']) for i in range(1,7)]
for nm,f in(('mean of before+after',lambda v:np.mean(v)),('after',lambda v:v[-1]),('before',lambda v:v[0])):
    M=[np.mean([f(v) for v in t[i]]) for i in range(1,7)];print('temp',nm,round(min(M),1),round(max(M),1),'r,p',np.round(stats.pearsonr(M,G),3))
print('all',min(min(v) for x in t.values() for v in x),max(max(v) for x in t.values() for v in x),'batt',re.findall(r'batt=(\d+)',L)[0],re.findall(r'batt=(\d+)',L)[-1],'cap6 start',sorted(int(re.search(r'cap6=(\d+)',b).group(1)) for b in blk if b.startswith('=== '))[-3:],'times',re.findall(r'=== \S+ ([\d:]+)',L)[0],re.findall(r'=== \S+ ([\d:]+)',L)[-1])
u=rows(R+'2026-09-16/decode_15r/ufs_qd.csv');q={}
for x in u:
    if x['mode']=='direct' and x['pattern']=='rand' and x['size_kb']=='1024':q.setdefault(int(x['threads']),[]).append(float(x['MBps']))
print('qd 16,32 vs 8 (.99,.99)',{k:round(np.median(v)/np.median(q[8]),2) for k,v in sorted(q.items())})
c=J('2026-09-17/cache_qwen3_phone_sizes.json')['rows'];print('per-layer vs global',[(r['cache_experts'],round(100*r['lru_hit__per_layer_atomic'],1),round(100*r['lru_hit__global_atomic'],1)) for r in c])
import sys;sys.path.insert(0,B+'analysis');sys.path.insert(0,B+'moe-phone/gates');import replay_policies as r,cache_sim as cs
e,LL,E=r.ev('Qwen3-30B-A3B-q4_0',8192);print('per-layer/shared LRU (900: 42.0/0.0; 1000: 47.9/47.6; 5000: 87.0/87.5; max lead 3.9)',[(m,round(100*cs.lru_hits_events(e,round(m*1966/5000))/e.size,1),round(100*r.lru(e,round(m*1966/5000)),1)) for m in(900,1000,1500,2000,2500,3000,4000,5000)])
for n in('Qwen3-30B-A3B-q4_0','OLMoE-1B-7B-0924-q4_0','gpt-oss-20b-mxfp4','granite-3.1-3b-a800m-q4_0','granite-3.1-1b-a400m-q4_0'):
    e,LL,E=r.ev(n,32768);k=e.shape[2];tp=np.mean([np.sort(np.bincount((e[:,l]-l*E).ravel(),minlength=E))[::-1][:E//4].sum()/e[:,l].size for l in range(LL)]);print('Table 9',n[:14],'k/E',100*k/E,'top quarter',round(100*tp,1))
for f in('Qwen3-30B-A3B','gpt-oss-20b','granite-3.1-3b-a800m','granite-3.1-1b-a400m'):print('rho 2',f,[round(100*x['observed'],1) for x in J(f'2026-09-16/s9_result_{f}.json')['test']['rows'] if x['rho']==2])
v=J('2026-09-17/verify_cost.json');by={}
for x in v['runs']:by.setdefault(x['N'],{})[x['rep']]=x['s_per_decode']
print('verify cost (1.71,2.37,3.71)',{N:round(np.median([by[N][k]/by[1][k] for k in by[N]]),2) for N in by},{N:round(np.mean([by[N][k] for k in by[N]])/np.mean(list(by[1].values())),2) for N in by})
a=J('2026-09-18/draft_accept_qwen3_0.6b.json');m=a['match'];p=np.mean(m);print('draft',len(m),round(p,3),[k for k in a if k not in('match',)][:12]);print(json.dumps(J('2026-09-18/draft_accept_sim.json'))[:700])
print('colibri',[round(x['ratio_pred_over_measured'],2) for g in J('2026-09-16/external_validation_colibri.json')['by_cold_bytes'].values() for x in g['rows']])
for f,ks in(('2026-09-17/bmoe_pin2.json',None),('2026-09-17/bmoe_cache.json',None)):
    d={}
    for x in J(f)['runs']:d.setdefault(x['cell'],[]).append((x['decode_tok_s'],x['compute_s_per_token'],x['cache_hit_pct'],x['budget_MiB']))
    print(f,{k:(round(np.median([y[0] for y in v]),2),round(1000*np.median([y[1] for y in v])),np.median([y[2] for y in v]),[round(y[3]) for y in v]) for k,v in d.items()})
print('slru',json.dumps(J('2026-09-18/slru_decode.json'))[:900]);s=J('2026-09-18/specadopt_summary.json')['cells'];print({k:(round(v['decode_tok_s_median'],2),v['stall_ms_median'],v['cache_mgmt_ms_median'],v['spec_useful_median']) for k,v in s.items()})
