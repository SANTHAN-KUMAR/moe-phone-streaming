"""Replay of LRU, segmented LRU and decayed-frequency eviction on a recorded routing trace (Table 7).
Usage: python replay_policies.py q 1000,2000,4000,5000   (cache sizes in MiB)"""
import os;HERE=os.path.dirname(os.path.abspath(__file__));REPO=os.path.dirname(HERE).replace(os.sep,'/')
# decayed-frequency, LRU, SLRU shared-cache replay; events served hits first, then insert, then trim
import sys,numpy as np,json
from collections import OrderedDict
import heapq
R=REPO+'/moe-phone/results/2026-09-16/traces_%s-llamacpp.npz'
def ev(name,T):
    z=np.load(R%name);E=int(z['num_experts']);L=len(z.files)-1
    return np.stack([z[f'L{l}'][:T].astype(np.int64)+l*E for l in range(L)],1),L,E
def lru(e,N):
    c=OrderedDict();h=0
    for row in e.reshape(-1,e.shape[2]).tolist():
        miss=[]
        for k in row:
            if k in c:h+=1;c.move_to_end(k)
            else:miss.append(k)
        for k in miss:c[k]=None
        while len(c)>N:c.popitem(last=False)
    return h/e.size
def dec(e,N,hl=8):
    g=2**(1/hl);w=1.;s={};last={};h=0;t=0;heap=[]
    for tok in e.tolist():
        w*=g
        if w>1e150:
            for k in s:s[k]/=w
            for k in (old if KEEP else ()):old[k]/=w
            w=1.;heap=[(s[k],last[k],k) for k in s];heapq.heapify(heap)
        for row in tok:
            for k in row:
                t+=1
                if k in s:h+=1;s[k]+=w
                else:s[k]=old.pop(k,0)+w if KEEP else w
                last[k]=t;heapq.heappush(heap,(s[k],t,k))
            cur=set(row);held=[]
            while len(s)>N:
                a,b,k=heapq.heappop(heap)
                if k not in s or s[k]!=a or last[k]!=b:continue
                if k in cur:held.append((a,b,k));continue
                if KEEP:old[k]=s[k]
                del s[k]
            for x in held:heapq.heappush(heap,x)
    return h/e.size
def slru(e,N,p):
    P=int(p*N);pr=OrderedDict();pt=OrderedDict();h=0
    for row in e.reshape(-1,e.shape[2]).tolist():
        miss=[]
        for k in row:
            if k in pt:h+=1;pt.move_to_end(k)
            elif k in pr:h+=1;del pr[k];pt[k]=None
            else:miss.append(k)
        while len(pt)>P:
            k,_=pt.popitem(last=False);pr[k]=None
        for k in miss:pr[k]=None
        while len(pr)+len(pt)>N:
            (pr if pr else pt).popitem(last=False)
    return h/e.size
if __name__=='__main__':
    mode=sys.argv[1]
    if mode=='q':
        e,L,E=ev('Qwen3-30B-A3B-q4_0',8192);b=2.6676e6
        for m in map(int,sys.argv[2].split(',')):
            N=round(m*1966/5000)
            o=[f'{m} N={N}',f'LRU {100*lru(e,N):.1f}']
            o+= [f'S80 {100*slru(e,N,.8):.1f}']
            for KEEP in (True,):
                old={};o.append(f'dec(keep={KEEP}) {100*dec(e,N):.1f}')
            print(' | '.join(o),flush=True)
