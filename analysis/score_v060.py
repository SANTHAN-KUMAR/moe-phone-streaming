"""Score bmoe_v060_h2h.sh sessions. Rule fixed in that script before any row: paired within a round; decisive = SE/|mean| < 0.5 and the
same sign in all but at most one round. Every row is listed; a row counts only if exit 0, no foreign engine, Awake throughout, on battery."""
import sys,json,math,pathlib,statistics as st
from summarize_december import rows
root=pathlib.Path(sys.argv[1]); rs=rows(root); arms=list(dict.fromkeys(r["setup"] for r in sorted(rs,key=lambda r:(r["round"],r["time"]))))
kept=[r for r in rs if not r["dropped"]]; print(root.name,f"{len(kept)}/{len(rs)} rows kept",{r["tag"]:r["dropped"] for r in rs if r["dropped"]} or "")
for a in arms:
    g=[r for r in kept if r["setup"]==a]; m=lambda k:st.mean(r[k] for r in g)
    print(f"  {a:5} n={len(g)} tok/s {m('tok_s'):.3f} (sd {st.stdev(r['tok_s'] for r in g):.3f}; {', '.join('%.2f'%r['tok_s'] for r in sorted(g,key=lambda r:r['round']))})  compute {m('compute_ms'):.0f} mgmt {m('mgmt_ms'):.0f} stall {m('stall_ms'):.0f} ms  hit {m('hit_pct'):.1f}%  {m('read_MiB_tok'):.0f} MiB/tok  prefill {m('prefill_tps'):.1f}  n_prompt {sorted({r['n_prompt'] for r in g})}")
out=[]
for a in arms:
    if a=="ours": continue
    x={r["round"]:r["tok_s"] for r in kept if r["setup"]=="ours"}; y={r["round"]:r["tok_s"] for r in kept if r["setup"]==a}
    k=sorted(x.keys()&y.keys()); d=[x[i]-y[i] for i in k]; mean,se=st.mean(d),st.stdev(d)/math.sqrt(len(d)); same=sum((v>0)==(mean>0) for v in d)
    dec=se/abs(mean)<0.5 and same>=len(d)-1; ratio=st.mean(x[i] for i in k)/st.mean(y[i] for i in k)
    print(f"  ours vs {a}: {mean:+.3f} tok/s, ratio {ratio:.2f}, SE {se:.3f}, same sign {same}/{len(d)}, {'DECISIVE' if dec else 'not resolved'}"); out.append(dict(arm=a,mean=mean,se=se,ratio=ratio,same=same,n=len(d),decisive=dec))
json.dump(dict(rows=rs,versus=out),open(root.with_name(root.name+"_summary.json"),"w"),indent=1)
