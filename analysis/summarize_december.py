"""Summarise bmoe_paper2.sh result folders. Usage: python summarize_december.py RESULT_DIR [--out FILE.json]

Every row is listed, failed and slow ones included. A row enters the comparisons only if it passes the keep
rule used for the head-to-head: exit 0, no foreign engine process, Awake at start and end. For non-smoke runs
it must also be on battery. Speed is never a reason to drop a row.
Differences are paired within a round; decisive = SE/|mean| < 0.5 and the sign holds in all but at most one round.
"""
import argparse, json, math, pathlib, re, statistics as st

ORDER = ["base", "A", "B", "C", "full"]
STEPS = [("A", "base"), ("B", "A"), ("C", "B"), ("full", "C"), ("full", "base"), ("full", "B")]
KEYS = {"tok_s": "tok/s", "prefill_tps": "prefill_tps", "ttft_s": None, "compute_ms": "compute_s/tok",
        "stall_ms": "stall_s/tok", "mgmt_ms": "mgmt_s/tok", "hit_pct": "cache_hit_pct", "budget_MiB": "cache_budget_MiB",
        "read_MiB_tok": None, "n_prompt": "n_prompt", "tokens": "tokens"}


def rows(root):
    log, cur, out = (root / "log.txt").read_text(encoding="utf-8", errors="replace"), None, {}
    for line in log.splitlines():
        if m := re.match(r"=== ((\w+?)_(\w+)_rep(\d+)) (\S+) (.*)", line):
            cur = m[1]
            g = lambda p: (x[1] if (x := re.search(p, m[6])) else None)
            out[cur] = dict(tag=cur, setup=m[2], prompt=m[3], round=int(m[4]), time=m[5], batt=g(r"batt=(\d+)"),
                            powered=g(r"powered=\[([^\]]*)\]"), wake_start=g(r"wake_start=(\S+)"),
                            foreign=g(r"foreign=\[([^\]]*)\]"), skin_start=g(r"shell_front_mC=(\d+)"), exit=None)
        elif (m := re.match(r"exit=(\d+) AFTER (.*)", line)) and cur:
            g = lambda p: (x[1] if (x := re.search(p, m[2])) else None)
            out[cur].update(exit=int(m[1]), wake_end=g(r"wake=(\S+)"), thermal_end=g(r"status=(\S+)"),
                            cap0=g(r"cap0=(\d+)"), cap6=g(r"cap6=(\d+)"), skin_end=g(r"shell_front_mC=(\d+)"))
        elif line.startswith("REWAKE") and cur and out[cur]["exit"] is None:
            out[cur]["dozed"] = True
        elif m := re.match(r"text_match (\S+) (\S+)", line):
            if m[1] in out: out[m[1]]["text"] = m[2]
    for tag, r in out.items():
        f = root / f"{tag}.csv"
        s = re.findall(r"^# summary (.*)$", f.read_text(errors="replace"), re.M) if f.exists() else []
        kv = {k: float(v) for k, v in re.findall(r"(\S+)=([-\d.]+)", s[-1])} if s else {}
        if kv:
            for k, src in KEYS.items():
                if src: r[k] = kv.get(src, float("nan")) * (1000 if k.endswith("_ms") else 1)
            r["read_MiB_tok"] = kv["read_MiB"] / kv["tokens"]
            r["ttft_s"] = kv["load_s"] + kv["prefill_s"]
        why = []
        if r["exit"] != 0: why.append(f"exit={r['exit']}")
        if not kv: why.append("no summary")
        if r["foreign"]: why.append("foreign process")
        if r["wake_start"] != "Awake" or r.get("wake_end") != "Awake": why.append("not awake")
        if r.get("dozed"): why.append("dozed mid-run")
        if r["powered"] and "smoke" not in root.name: why.append("on charger")
        r["dropped"] = "; ".join(why)
    return list(out.values())


def paired(kept, prompt, a, b, key):
    get = lambda s: {r["round"]: r[key] for r in kept if r["prompt"] == prompt and r["setup"] == s}
    x, y = get(a), get(b); d = [x[i] - y[i] for i in sorted(x.keys() & y.keys())]
    if len(d) < 2: return None
    m, se = st.mean(d), st.stdev(d) / math.sqrt(len(d))
    same = sum((v > 0) == (m > 0) for v in d)
    base = st.mean(y[i] for i in x.keys() & y.keys())
    return dict(step=f"{a}-{b}", n=len(d), mean=m, se=se, pct=100 * m / base if base else None, same_sign=same,
                decisive=bool(m) and se / abs(m) < 0.5 and same >= len(d) - 1)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("root", type=pathlib.Path); ap.add_argument("--out", type=pathlib.Path)
    a = ap.parse_args(); rs = rows(a.root); kept = [r for r in rs if not r["dropped"]]
    res = dict(source=a.root.name, n_rows=len(rs), n_kept=len(kept), dropped={r["tag"]: r["dropped"] for r in rs if r["dropped"]},
               text_differs=[r["tag"] for r in rs if r.get("text") == "DIFFERS"], means=[], steps=[], rows=rs)
    print(f"{a.root.name}: {len(kept)}/{len(rs)} rows kept; dropped {res['dropped'] or 'none'}; text differs {res['text_differs'] or 'none'}")
    for p in dict.fromkeys(r["prompt"] for r in rs):
        print(f"\n[{p}]  setup  n  tok/s (sd)     prefill  compute  stall  mgmt ms  hit%  MiB/tok  budget")
        for s in ORDER:
            g = [r for r in kept if r["prompt"] == p and r["setup"] == s]
            if not g: continue
            mean = {k: st.mean(r[k] for r in g) for k in KEYS}
            sd = st.stdev(r["tok_s"] for r in g) if len(g) > 1 else 0.0
            res["means"].append(dict(prompt=p, setup=s, n=len(g), tok_s_sd=sd, **mean))
            print(f"{'':8}{s:>5} {len(g):>2}  {mean['tok_s']:.3f} ({sd:.3f})  {mean['prefill_tps']:6.2f}  {mean['compute_ms']:6.1f}  {mean['stall_ms']:5.1f}  "
                  f"{mean['mgmt_ms']:5.1f}   {mean['hit_pct']:5.1f}  {mean['read_MiB_tok']:6.1f}  {mean['budget_MiB']:6.0f}")
        for x, y in STEPS:
            t = paired(kept, p, x, y, "tok_s")
            if t:
                res["steps"].append(dict(prompt=p, **t))
                print(f"  {t['step']:>10}: {t['mean']:+.3f} tok/s ({t['pct']:+.1f}%), SE {t['se']:.3f}, same sign {t['same_sign']}/{t['n']}, {'DECISIVE' if t['decisive'] else 'not resolved'}")
    if a.out: a.out.write_text(json.dumps(res, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
