# Independent check of Eq. (2) and of decayed frequency on one test model. Cache sizes are OUR grid, not the paper's.
import sys,replay_policies as r
r.KEEP=True
name=sys.argv[1];e,L,E=r.ev(name,4096);R=L*e.shape[2];tot=L*E
bad=ok=win_out=n=0;worst=9;lowlru=0;belowlru=0;belowbest=0;wd=0;sz=0
for f in(.15,.2,.3,.4,.5,.6):
    N=round(f*tot)
    if N<=1.05*R: continue
    h=r.lru(e,N);r.old={};d=r.dec(e,N);S=[r.slru(e,N,p) for p in(.5,.6,.7,.8,.9)];sz+=1
    belowlru+=d<h;belowbest+=d<max(S);wd=min(wd,d-h,d-max(S))
    for p,s in zip((.5,.6,.7,.8,.9),S):
        n+=1
        if (1-p)*N>=2*(1-h)*R: ok+=1;bad+=s<=h;worst=min(worst,100*(s-h))
        else: win_out+=s>h
print(f'{name}: {n} settings, rule admits {ok}, of which losing {bad} (smallest change {worst:+.2f} pts); outside rule SLRU wins {win_out}; decayed below LRU {belowlru}/{sz}, below best SLRU {belowbest}/{sz}, worst gap {100*wd:+.2f} pts')
