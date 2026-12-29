"""All figures of the article, drawn from the raw data in this repository, as vector PDF and as PNG (600 dpi).
Usage: python figures.py [numbers...]      Figs. 4 and 5 take about a minute; Fig. 5 needs cross_model_sweep.json."""
import collections, csv, glob, json, os, re, sys
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import FancyBboxPatch, Rectangle
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(HERE); R = os.path.join(REPO, 'moe-phone', 'results')
OUT = os.path.join(REPO, 'paper', 'figures')
DARK, BLUE, LIGHT, ORANGE, GRAY, GREEN = '#1656ad', '#217adf', '#85b8f3', '#f4712f', '#8a8a8a', '#0bb391'
plt.rcParams.update({'pdf.fonttype': 42, 'font.family': ['Arial', 'DejaVu Sans'], 'font.size': 8, 'axes.titlesize': 8.5, 'axes.titlelocation': 'left',
    'axes.spines.top': False, 'axes.spines.right': False, 'axes.edgecolor': '#777', 'xtick.color': '#444', 'ytick.color': '#444',
    'axes.axisbelow': True, 'legend.frameon': False, 'legend.fontsize': 7.5, 'grid.color': '#e2e2e2', 'grid.linewidth': .7})
W = 6.3
def rows(f):
    with open(f, encoding='utf8') as h: return list(csv.DictReader(l for l in h if not l.startswith(('#', 'mode='))))
def J(p): return json.load(open(os.path.join(R, p), encoding='utf8'))
def save(fig, n):
    for ext in ('pdf', 'png'): fig.savefig(os.path.join(OUT, f'Figure_{n}.{ext}'), dpi=600, bbox_inches='tight', pad_inches=.03)
    plt.close(fig)
def hbar(ax, y, parts, h=.7, fmt='{:.1f}'):
    x = 0
    for v, c, tc in zip(parts, (DARK, ORANGE, LIGHT), 'wkk'):
        ax.barh(y, v, h, x, color=c, edgecolor='w', lw=1); ax.text(x+v/2, y, fmt.format(v), ha='center', va='center', color=tc); x += v
    return x
CSM = [Rectangle((0, 0), 1, 1, color=c) for c in (DARK, ORANGE, LIGHT)], ['Compute C', 'I/O stall S', 'Cache management M']
def h2h():
    D = os.path.join(R, '2026-09-19/bmoe_h2h/bmoe_h2h_ab_20260919_2155')
    return {a: [rows(os.path.join(D, f'{a}_rep{i}{s}.csv')) for i in range(1, 7) for s in 'ab'] for a in ('base', 'stack')}
def col(r, c): return np.array([float(x[c]) for x in r])

def fig1():
    fig = plt.figure(figsize=(W, 3.82)); ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, 1230); ax.set_ylim(752, 0); ax.axis('off')
    for y, h, t in ((0, 168, 'Compute\nthreads\n(cpu4–7)'), (238, 180, 'DRAM'), (475, 156, 'I/O lanes\n(cpu0–3)'), (672, 80, 'Flash')):
        ax.add_patch(Rectangle((0, y), 1230, h, color='#f5f5f5', lw=0)); ax.text(66, y+h/2, t, ha='center', va='center', weight='bold')
    def box(x, y, w, h, t, fc='#dbe9fd', ec=DARK, ls='-', fs=7.2, ty=None):
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle='round,pad=0,rounding_size=7', fc=fc, ec=ec, ls=ls, lw=.9)); ax.text(x+w/2, ty or y+h/2, t, ha='center', va='center', fontsize=fs, linespacing=1.15)
    for x, w, t in ((146, 138, 'Attention\nlayer ℓ'), (299, 116, 'Gate ℓ\n8 of 128'), (430, 182, 'Experts ℓ\n(resident)'), (716, 101, 'Experts\nℓ (late)'), (840, 131, 'Attention\nlayer ℓ+1'), (986, 104, 'Gate ℓ+1'), (1105, 119, 'Experts\nℓ+1')): box(x, 38, w, 93, t)
    box(626, 38, 76, 93, 'Stall', '#fde3d5', ORANGE)
    box(146, 262, 157, 131, 'Dense weights\n1.0 GB,\nalways\nresident', '#ebebeb', GRAY); box(421, 251, 575, 153, 'Expert cache, auto-sized, at most 5,000 MiB', 'w', ty=274)
    box(440, 304, 175, 83, 'Probation\n20%', '#f3f8ff'); box(708, 304, 270, 83, 'Protected segment, 80%')
    box(427, 504, 182, 97, 'Demand reads:\nmissing experts of ℓ', '#fde3d5', ORANGE, fs=6.6); box(640, 504, 232, 97, 'Speculative reads for ℓ+1\n(at most 2 per layer)', 'w', ORANGE, (0, (4, 2)), 6.6)
    box(927, 489, 297, 127, 'Adoption at ℓ+1\nconfirmed: insert, warm end\nwrong, not started: cancel\nwrong, started: insert, cold end', 'w', '#666', fs=6.4)
    box(146, 681, 1078, 60, 'Unmodified model file, 17.4 GB: 48 layers × 128 experts, three projections of 0.88 MB per expert', '#ebebeb', GRAY, fs=6.9)
    def arrow(p, c='#666', ls='-'):
        if len(p) > 2: ax.plot(*zip(*p[:-1]), color=c, ls=ls, lw=1, solid_joinstyle='miter')
        ax.annotate('', p[-1], p[-2], arrowprops=dict(arrowstyle='-|>', color=c, lw=1, ls=ls, shrinkA=0, shrinkB=0, mutation_scale=7))
    def lab(x, y, t, bg='w'): ax.text(x, y, t, ha='center', va='center', fontsize=6.4, color='#666', bbox=dict(fc=bg, ec='none', pad=.8), linespacing=1.1)
    arrow([(385, 131), (385, 552), (425, 552)]); arrow([(340, 131), (340, 456), (753, 456), (753, 500)], ls=(0, (4, 2)))
    arrow([(521, 251), (521, 134)]); arrow([(765, 251), (765, 134)]); arrow([(1052, 131), (1052, 486)]); arrow([(616, 321), (706, 321)]); arrow([(706, 368), (618, 368)])
    arrow([(497, 504), (497, 390)], ORANGE); arrow([(978, 489), (978, 429), (572, 429), (572, 390)], ORANGE); arrow([(874, 552), (924, 552)]); arrow([(518, 681), (518, 604)], '#a5a5a5'); arrow([(753, 681), (753, 604)], '#a5a5a5')
    for x, y, t in ((385, 198, 'misses'), (521, 198, 'hits'), (765, 198, 'data ready'), (1052, 198, 'true set known'), (865, 429, 'insert')): lab(x, y, t)
    for x, y, t in ((662, 299, 'hit'), (662, 346, 'tail'), (457, 431, 'insert'), (278, 446, 'gate of ℓ+1 on\nstale state')): ax.text(x, y, t, ha='center', va='center', fontsize=6.4, color='#666', linespacing=1.1)
    save(fig, 1)

def fig2():
    fig, (a, b) = plt.subplots(1, 2, figsize=(W, 2.15), gridspec_kw={'width_ratios': [1.45, 1], 'wspace': .2}); d = collections.defaultdict(list)
    for x in rows(os.path.join(R, '2026-09-14/ufs_15r.csv')):
        if x['mode'] == 'direct' and x['pattern'] == 'rand': d[int(x['threads']), int(x['size_kb'])].append(float(x['MBps'])/1000)
    sz = sorted({s for _, s in d}); a.axvspan(10-.5+.25+7.75-10, 8, color='#fde3d5', lw=0)
    for t, c in ((1, LIGHT), (2, '#4b97ea'), (4, DARK), (8, '#0c3b7d')): a.plot(range(len(sz)), [np.median(d[t, s]) for s in sz], '-o', color=c, ms=3.6, mec='w', mew=.6, lw=1.4, label=f'{t} thread'+'s'*(t > 1))
    a.set_xticks(range(0, len(sz), 2), ['4 KB', '16 KB', '64 KB', '256 KB', '1 MB', '4 MB']); a.set_ylim(0, 3.1); a.set_ylabel('Read bandwidth (GB/s)'); a.set_xlabel('Request size'); a.legend(loc='upper left'); a.grid(axis='y'); a.set_title('(a) Flash, direct random reads')
    a.text(7.4, .3, 'one expert\nprojection', ha='right', va='center', color='#666', fontsize=7)
    m = collections.defaultdict(list)
    for x in rows(os.path.join(R, '2026-09-16/dram_15r_app.csv')):
        if float(x['min_cpu_over_wall']) >= .9: m[int(x['threads'])].append(float(x['GBps']))
    ts = sorted(m); v = [np.median(m[t]) for t in ts]; q = [np.percentile(m[t], (25, 75)) for t in ts]
    b.bar(range(len(ts)), v, .5, color=BLUE, yerr=[[x-y[0] for x, y in zip(v, q)], [y[1]-x for x, y in zip(v, q)]], error_kw=dict(capsize=2.5, lw=1))
    for i, (x, y) in enumerate(zip(v, q)): b.text(i, max(x, y[1])+1, f'{x:.1f}', ha='center', va='bottom')
    b.set_xticks(range(len(ts)), ts); b.set_ylim(0, 72); b.set_ylabel('Read bandwidth (GB/s)'); b.set_xlabel('Threads'); b.grid(axis='y'); b.set_title('(b) DRAM'); print('Fig. 2: 1 MB, 8 threads', round(np.median(d[8, 1024]), 2), '| 4 KB, 8 threads', round(np.median(d[8, 4]), 3), '| DRAM', np.round(v, 1)); save(fig, 2)

def fig3():
    fig, (a, b) = plt.subplots(1, 2, figsize=(W, 2.2), gridspec_kw={'width_ratios': [1, 1.15], 'wspace': .24})
    for i, (k, l) in enumerate((('freshboot_', 'Fresh boot'), ('', 'Early session'), ('lowpressure_', 'After hours of use'), ('killall_', 'After kill-all'))):
        v = sorted(max(int(x['VmRSS_MB']) for x in rows(p) if (x['VmRSS_MB'] or '').isdigit()) for p in glob.glob(os.path.join(R, f'2026-09-14/memprobe_15r_file_{k}r?.csv')))
        a.plot([v[0], v[-1]], [i, i], color='#9cc6f7', lw=5, solid_capstyle='butt'); a.plot(v, [i]*3, 'o', color=BLUE, ms=5, mec='w', mew=.7); a.text(v[-1]+170, i, f'{int(np.median(v)):,}', va='center'); print('Fig. 3a', l, v)
    a.set_yticks(range(4), ['Fresh boot', 'Early session', 'After hours of use', 'After kill-all']); a.tick_params(axis='y', length=0); a.set_ylim(3.6, -.6); a.set_xlim(0, 6700); a.set_xticks([0, 2000, 4000, 6000], ['0', '2,000', '4,000', '6,000']); a.grid(axis='x'); a.set_xlabel('Memory the app kept resident (MiB)'); a.set_title('(a) Memory, three runs per state')
    c = J('2026-09-18/cap_vs_temp.json')['rows']; x = [r['shell_C'] for r in c]; y = [r['cap6_median_GHz'] for r in c]; b.axhline(3.8016, color='#666', ls=(0, (5, 3)), lw=1); b.plot(x, y, color='#9cc6f7', lw=1.3); b.scatter(x, y, [10+r['n']*1.05 for r in c], color=BLUE, ec='w', lw=.5, zorder=3)
    b.text(44.4, 3.88, 'hardware maximum, 3.80 GHz', ha='right', va='bottom', color='#666', fontsize=7, bbox=dict(fc='w', ec='none', pad=.6)); b.text(40.5, 1.88, '1.65 GHz', ha='center', va='bottom'); b.set_ylim(0, 4.35); b.set_xticks(range(28, 45, 4)); b.grid(axis='y'); b.set_ylabel('Median cap, prime cores (GHz)'); b.set_xlabel('Shell temperature (°C)'); b.set_title('(b) Clock cap'); save(fig, 3)

TR = (('Qwen3-30B-A3B', 'Qwen3-30B-A3B-q4_0'), ('OLMoE-1B-7B', 'OLMoE-1B-7B-0924-q4_0'), ('gpt-oss-20b', 'gpt-oss-20b-mxfp4'), ('g3', 'granite-3.1-3b-a800m-q4_0'), ('g1', 'granite-3.1-1b-a400m-q4_0'))
def fig4():
    import replay_policies as r
    sys.path.insert(0, os.path.join(REPO, 'moe-phone', 'gates')); from cache_sim import belady_hits
    fig, (a, b) = plt.subplots(1, 2, figsize=(W, 2.5), gridspec_kw={'width_ratios': [1, 1.17], 'wspace': .2}); X = 2**np.arange(9)
    for (l, n), c in list(zip(TR, (BLUE, ORANGE, '#b3b3b3', '#b3b3b3', '#b3b3b3')))[::-1]:
        e, L, E = r.ev(n, 32768); T, _, k = e.shape; hist = np.zeros(X[-1]+1, int); last = np.full(L*E, -10**9)
        for t in range(T):
            f = e[t].ravel(); g = t-last[f]; g = g[g <= X[-1]]; hist += np.bincount(g, minlength=len(hist)); last[f] = t
        y = [100*hist[:x+1].sum()/e.size for x in X]; a.plot(range(9), y, '-o', color=c, ms=3 if c != '#b3b3b3' else 2.2, mec='w', mew=.4, lw=1.7 if c != '#b3b3b3' else 1.1); print('Fig. 4a', l, 'next token', round(y[0], 1), '| 16', round(y[4], 1), '| 64', round(y[6], 1))
    a.set_xticks(range(0, 9, 2), X[::2]); a.set_ylim(0, 103); a.grid(axis='y'); a.set_ylabel('Expert requests (%)'); a.set_xlabel('Tokens since the expert was last used'); a.set_title('(a) Reuse of experts')
    a.legend([Line2D([], [], color=c, marker='o', ms=m, mec='w', mew=.4, lw=w) for c, m, w in ((BLUE, 3, 1.7), (ORANGE, 3, 1.7), ('#b3b3b3', 2.2, 1.1))], ['Qwen3-30B-A3B', 'OLMoE-1B-7B', 'gpt-oss-20b, Granite (two models)'], loc='lower right', bbox_to_anchor=(1.0, 0))
    e, L, E = r.ev(TR[0][1], 8192); M = range(1, 9); N = [round(m*1000*1966/5000) for m in M]
    be, lr, sl = [[100*f(n) for n in N] for f in (lambda n: belady_hits(e.reshape(-1), n)/e.size, lambda n: r.lru(e, n), lambda n: r.slru(e, n, .8))]; print('Fig. 4b Belady', np.round(be, 1), 'LRU', np.round(lr, 1), 'SLRU', np.round(sl, 1))
    b.plot(M, be, color='#666', ls=(0, (5, 2)), lw=1.4, label='Belady (offline optimum)'); b.plot(M, lr, color=BLUE, lw=1.9, label='LRU'); b.plot(M, sl, color=GREEN, lw=1.9, label='Segmented LRU, 80% protected')
    b.plot([4, 4.9], [78.0, 85.3], 'o', mfc='w', mec=BLUE, mew=1.5, ms=5.5, label='LRU, measured on the phone'); b.plot([5.1], [86.6], 'D', mfc='w', mec=GREEN, mew=1.4, ms=5, label='Segmented LRU, measured')
    b.set_ylim(0, 103); b.set_xticks(list(M)); b.grid(axis='y'); b.set_ylabel('Hit rate (%)'); b.set_xlabel('Cache size (1,000 MiB)'); b.legend(loc='lower right'); b.set_title('(b) Qwen3-30B-A3B, cache policies'); save(fig, 4)

def fig5():
    S = json.load(open(os.path.join(HERE, 'cross_model_sweep.json'))); fig, ax = plt.subplots(figsize=(4.65, 2.7)); ax.axvspan(2, 50, color='#edf5fe', lw=0); ax.axhline(0, color='#555', lw=1); ax.axvline(2, color='k', ls=(0, (4, 2.5)), lw=1)
    for q, m, c, l in ((True, 'D', GRAY, 'Qwen3-30B-A3B (rule read off here)'), (False, 'o', BLUE, 'Four other models (rule tested here)')):
        p = [((1-s)*x['slots']/((1-x['lru'])*x['requests']), 100*(v-x['lru'])) for x in S if ('Qwen' in x['model']) == q for s, v in zip((.5, .6, .7, .8, .9), x['slru'])]; ax.plot(*zip(*p), m, color=c, ms=4.4 if q else 4.6, mec='w', mew=.5, ls='', label=l); print('Fig. 5', len(p), 'settings')
    ax.set_xscale('log'); ax.set_xlim(.08, 50); ax.set_ylim(-49, 17); ax.set_xticks([.1, .2, .5, 1, 2, 5, 10, 20], ['0.1', '0.2', '0.5', '1', '2', '5', '10', '20']); ax.minorticks_off(); ax.set_yticks(range(-40, 11, 10), ['−40', '−30', '−20', '−10', '0', '+10'])
    ax.grid(axis='y'); ax.text(2.25, -44, 'rule satisfied', va='center'); ax.legend(loc='upper left', handletextpad=.2, borderaxespad=0, fontsize=6.9, bbox_to_anchor=(-.01, 1.02)); ax.set_xlabel('Probation slots per miss of one token'); ax.set_ylabel('Hit rate, segmented LRU\nminus LRU (points)'); save(fig, 5)

def fig6():
    fig, ax = plt.subplots(1, 4, figsize=(W, 1.55), sharey=True, gridspec_kw={'wspace': .09})
    for a, (t, f) in zip(ax, (('Granite-3.1-1B-A400M', 'granite-3.1-1b-a400m'), ('Granite-3.1-3B-A800M', 'granite-3.1-3b-a800m'), ('gpt-oss-20b', 'gpt-oss-20b'), ('Qwen3-30B-A3B', 'Qwen3-30B-A3B'))):
        q = J(f'2026-09-16/s9_result_{f}.json')['test']; x = [r['rho'] for r in q['rows']]
        a.plot(x, [100*min(1, r['H_rho']) for r in q['rows']], color='#8f8f8f', ls=(0, (5, 2.5)), lw=1.3); a.plot(x, [100*min(1, r['H_floor']) for r in q['rows']], color='k', ls=(0, (1, 1.4)), lw=1.4); a.plot(x, [100*r['observed'] for r in q['rows']], '-o', color=BLUE, ms=3.2, mec='w', mew=.4, lw=1.6)
        a.set_title(t, fontsize=7.8); a.set_xticks(range(1, 5)); a.set_ylim(30, 103); a.set_yticks(range(40, 101, 20)); a.grid(axis='y'); a.set_xlabel('Slots per request, ρ'); print('Fig. 6', t, 'rmse', {k: round(v, 3) for k, v in q['rmse'].items()})
    ax[0].set_ylabel('LRU hit rate (%)'); fig.legend([Line2D([], [], color=BLUE, marker='o', ms=3.2, mec='w', mew=.4, lw=1.6), Line2D([], [], color='k', ls=(0, (1, 1.4)), lw=1.4), Line2D([], [], color='#8f8f8f', ls=(0, (5, 2.5)), lw=1.3)], ['Measured', 'Predicted, shifted by the cache fraction', 'Predicted, equal slots per request'], ncol=3, loc='upper center', bbox_to_anchor=(.5, -.17), handlelength=2.6); save(fig, 6)

def fig7():
    H = h2h(); fig, ax = plt.subplots(figsize=(W, 1.75))
    for y, (l, a, s) in zip((0, 1, 2.9, 3.9), (('Baseline, all 256 tokens', 'base', 0), ('Ours, all 256 tokens', 'stack', 0), ('Baseline, tokens 65–256', 'base', 64), ('Ours, tokens 65–256', 'stack', 64))):
        m = [np.mean([col(r, c)[s:].mean() for r in H[a]]) for c in ('compute_ms', 'stall_ms', 'mgmt_ms')]; t = np.mean([1000/(col(r, 'wall_ms')[s:].mean()) for r in H[a]])
        if not s: O = [open(f, encoding='utf8').read() for f in glob.glob(os.path.join(R, f'2026-09-19/bmoe_h2h/bmoe_h2h_ab_20260919_2155/{a}_rep*.csv'))]; m = [np.mean([1000*float(re.search(k+r'_s/tok=([\d.]+)', o).group(1)) for o in O]) for k in ('compute', 'stall', 'mgmt')]  # Table 11: the engine's own summary, rounded to 1 ms per run
        if not s: t = np.mean([float(re.search(r'\(([\d.]+) tok/s', open(f, encoding='utf8', errors='replace').read()).group(1)) for f in glob.glob(os.path.join(R, f'2026-09-19/bmoe_h2h/bmoe_h2h_ab_20260919_2155/{a}_rep*.out'))])
        x = hbar(ax, y, m, .74); ax.text(x+2.5, y, f'{x:.0f} ms,  {t:.2f} tokens/s', va='center'); print('Fig. 7', l, np.round(m, 1), round(t, 2))
    ax.set_yticks([0, 1, 2.9, 3.9], ['Baseline, all 256 tokens', 'Ours, all 256 tokens', 'Baseline, tokens 65–256', 'Ours, tokens 65–256']); ax.tick_params(axis='y', length=0); ax.invert_yaxis(); ax.set_xlim(0, 238); ax.set_xticks(range(0, 201, 50)); ax.grid(axis='x'); ax.set_xlabel('Decode time per token (ms)')
    ax.legend(*CSM, ncol=3, loc='lower center', bbox_to_anchor=(.4, 1.0), handlelength=2.2); save(fig, 7)

def fig8():
    H = h2h(); fig, (a, b) = plt.subplots(1, 2, figsize=(W, 2.2), gridspec_kw={'wspace': .24}); a.axvspan(0, 64, color='#f1f1f1', lw=0); a.text(32, 26, 'first 64\ntokens', ha='center', va='center', color='#666', fontsize=7)
    for k, c, l in (('base', GRAY, 'Baseline'), ('stack', BLUE, 'Ours')):
        w = np.array([col(r, 'wall_ms') for r in H[k]]); a.plot(np.arange(4.5, 256, 8), w.mean(0).reshape(32, 8).mean(1), color=c, lw=1.6, label=l); s = np.sort(w[:, 64:].ravel()); b.plot(s, 100*np.arange(1, len(s)+1)/len(s), color=c, lw=1.6, label=l)
    a.set_xlim(0, 257); a.set_xticks(range(0, 257, 64)); a.set_ylim(0, 292); a.grid(axis='y'); a.legend(ncol=2, loc='upper right'); a.set_xlabel('Generated token'); a.set_ylabel('Decode time (ms per token)'); a.set_title('(a) Along the run, mean of 12 runs')
    b.set_xlim(40, 400); b.set_ylim(0, 102); b.grid(axis='y'); b.legend(loc='lower right'); b.set_xlabel('Decode time (ms per token)'); b.set_ylabel('Tokens (%)'); b.set_title('(b) Distribution, tokens 65–256'); save(fig, 8)

def fig9():
    root = os.path.join(REPO, 'results', 'december'); d = {}
    for s in ('ablation_20261225_225328', 'prompts_20261226_000023', 'long_20261226_214517'):
        for f in glob.glob(os.path.join(root, 'bmoe_paper2_'+s, '*.csv')):
            k = re.match(r'(\w+?)_(\w+)_rep(\d+)\.csv', os.path.basename(f)).groups(); r = rows(f); d[k[0], k[1], int(k[2])] = {c: col(r, c).mean() for c in ('wall_ms', 'compute_ms', 'stall_ms', 'mgmt_ms')}
    fig, (a, b) = plt.subplots(1, 2, figsize=(W, 2.6), gridspec_kw={'width_ratios': [1.32, 1], 'wspace': .52}); S = (('base', 'Base'), ('A', 'A: + pinning'), ('B', 'B: + larger cache'), ('C', 'C: + segmented LRU'), ('full', 'Full: + prefetch,\nselective adoption'))
    for y, (s, _) in enumerate(S):
        x = hbar(a, y, [np.mean([d[s, 'essay', r][c] for r in range(1, 7)]) for c in ('compute_ms', 'stall_ms', 'mgmt_ms')], .62, '{:.0f}'); a.text(x+4, y, f"{np.mean([1000/d[s, 'essay', r]['wall_ms'] for r in range(1, 7)]):.2f}", weight='bold', va='center')
    a.set_yticks(range(5), [l for _, l in S]); a.set_ylim(4.55, -.85); a.set_xlim(0, 215); a.text(209, -.62, 'tokens/s', color='#666', ha='right', fontsize=7.5); a.set_xlabel('Time per token (ms)'); a.tick_params(axis='y', length=0); a.set_title('(a) Ablation, essay prompt'); a.grid(axis='x')
    P = (('essay', 'Essay, 34', 6), ('code', 'Code, 52', 3), ('math', 'Math, 93', 3), ('hindi', 'Hindi, 153', 3), ('long500', 'Long, 525', 3), ('long2000', 'Long, 1,853', 3))
    for y, (p, _, n) in enumerate(P):
        t = np.array([[1000/d[s, p, r]['wall_ms'] for r in range(1, n+1)] for s in ('B', 'full')]); m = 100*(t[1].mean()/t[0].mean()-1); b.plot(100*(t[1]/t[0]-1), [y]*n, 'o', color='#9ec9f7', ms=5, mew=0); b.plot([m, m], [y-.3, y+.3], color=DARK, lw=2.6, solid_capstyle='butt'); print('Fig. 9b', p, f'{m:+.1f}%')
    b.axvline(0, color='#666', lw=1); b.set_yticks(range(6), [l for _, l, _ in P]); b.set_ylim(5.6, -.9); b.set_xlim(-5, 15); b.set_xlabel('Decode rate, Full against B (%)'); b.set_ylabel('Prompt and its length (tokens)'); b.tick_params(axis='y', length=0); b.set_title('(b) Other prompts'); b.grid(axis='x')
    a.legend(CSM[0], ['Compute', 'I/O stall', 'Cache management'], ncol=3, loc='upper center', bbox_to_anchor=(.42, -.2), columnspacing=1.2, handlelength=1.2)
    b.legend([Line2D([], [], marker='o', color='#9ec9f7', ls='', ms=5, mew=0), Line2D([], [], marker='|', color=DARK, ls='', ms=9, mew=2.6)], ['One round', 'Mean'], ncol=2, loc='upper center', bbox_to_anchor=(.5, -.2), handlelength=.8); save(fig, 9)

def fig10():
    K = {r['tag'] for r in J('2026-09-18/stack_summary.json')['rows'] if r['kept']}; D = os.path.join(R, '2026-09-18/bmoe_stack/bmoe_stack_20260918_1728'); fig, ax = plt.subplots(figsize=(4.35, 2.55)); X = np.array([0, 341])
    for k, c, l in (('base', GRAY, 'LRU, no prefetch'), ('stack', BLUE, 'Segmented LRU and selective prefetch')):
        F = [rows(f) for f in sorted(glob.glob(f'{D}/{k}_rep*.csv')) if os.path.basename(f)[:-4] in K]; x = np.mean([col(r, 'read_bytes')[64:]/2**20 for r in F], 0); y = np.mean([col(r, 'stall_ms')[64:] for r in F], 0); q, i = np.polyfit(x, y, 1); e = y-i-q*x
        ax.plot(x, y, 'o', color=c, ms=3.4, mec='w', mew=.35, alpha=.75, label=l); ax.plot(X, i+q*X, color=c, lw=1.7); o = np.argsort(x)[:38]
        print(f'Fig. 10 {k}: {len(F)} runs, a {i:.1f} ms, b {q:.2f} ms/MiB, R2 {1-(e@e)/((y-y.mean())@(y-y.mean())):.2f}, Durbin-Watson {np.sum(np.diff(e)**2)/(e@e):.2f}, 38 smallest: {x[o].mean():.0f} MiB, {y[o].mean():.1f} ms')
        if k == 'base': ax.annotate('fit: 15.0 ms at zero bytes', (0, i), (10, 64), arrowprops=dict(arrowstyle='-', color='#666', lw=.7, relpos=(.45, 0)), va='center')
    ax.set_xlim(0, 345); ax.set_ylim(0, 138); ax.set_yticks(range(0, 121, 20)); ax.grid(axis='y'); ax.legend(loc='upper left', borderaxespad=0, handletextpad=.2, fontsize=7); ax.set_xlabel('Expert bytes read for the token (MiB)'); ax.set_ylabel('I/O stall of the token (ms)'); save(fig, 10)

def fig11():
    C = ('Expert matrix products', 'Dense matrix products', 'Routing gathers', 'Element-wise and norms', 'Output head', 'Attention kernel'); ms, tok = trace_split(); T = sum(ms.values()); fig, (a, b) = plt.subplots(1, 2, figsize=(W, 2.15), gridspec_kw={'width_ratios': [1.5, 1], 'wspace': .2}); v = [ms[c] for c in C]
    a.barh(range(6), v, .55, color=[DARK]+[LIGHT]*5); [a.text(x+1.2, i, f'{100*x/T:.0f}%', va='center') for i, x in enumerate(v)]; a.set_yticks(range(6), C); a.tick_params(axis='y', length=0); a.invert_yaxis(); a.set_xlim(0, 86); a.grid(axis='x'); a.set_xlabel('Typical time in the node trace (ms per token)'); a.set_title('(a) Where compute goes'); print('Fig. 11a', {c: round(100*x/T) for c, x in zip(C, v)}, 'total', round(T, 1), 'ms over', tok, 'tokens')
    t = open(os.path.join(R, '2026-09-19/repack_bench/README.md'), encoding='utf8').read(); g = [[float(x.strip(' *')) for x in l.split('|')[5:7]] for l in t.splitlines() if l.startswith(('| gate/up', '| down'))]
    for i, k in enumerate(g):
        for j, x in enumerate(k): b.bar(i+(j-.5)*.36, x, .33, color=(GRAY, BLUE)[j]); b.text(i+(j-.5)*.36, x+.5, f'{x:.1f}', ha='center', va='bottom')
    b.set_xticks([0, 1], ['gate / up', 'down']); b.set_ylim(0, 54); b.grid(axis='y'); b.set_ylabel('Weight bytes (GB/s)'); b.set_title('(b) Expert kernels'); b.legend([Rectangle((0, 0), 1, 1, color=c) for c in (GRAY, BLUE)], ['Generic Q4_0', 'Repacked i8mm'], loc='upper center', handlelength=1.4); save(fig, 11)
def trace_split():
    """Typical cost: median over tokens 65-128 for each type of node, times its count, summed. Means are not used, because waits for
    flash happen inside some nodes. gates/ceiling_ledger.py computes this from bmoe_trace/trace_nodes.csv."""
    c = J('2026-09-18/ceiling_ledger.json')['node_ledger']; k = c['categories']; q = c['expert_arith_ms_gate_as_up']; T = c['total_median_sum_ms']; e = k['expert_matmul']['median_sum_ms']
    n = rows(os.path.join(R, '2026-09-17/bmoe_trace/trace_nodes.csv')); n = [x for x in n if x['phase'] == '1']; steps = len({x['step'] for x in n})
    print(f"Fig. 11: sum of all nodes {sum(float(x['wall_ns']) for x in n)/1e6/steps:.1f} ms per token over {steps} tokens; sum of medians {T:.1f}; expert share with the time of 'up' for 'gate' {100*q/(T-e+q):.0f}%")
    m = dict(zip(('Expert matrix products', 'Dense matrix products', 'Routing gathers', 'Element-wise and norms', 'Output head', 'Attention kernel'), ('expert_matmul', 'dense_matmul', 'moe_weights_get_rows', 'small_ops', 'output_head', 'flash_attn')))
    return {a: k[b]['median_sum_ms'] for a, b in m.items()}, c['n_tokens']

def fig12():
    E = [r for r in J('2026-09-19/e1_summary.json')['rows'] if r['tag'].startswith('cap_')]; fig, (a, b) = plt.subplots(1, 2, figsize=(W, 1.75), gridspec_kw={'width_ratios': [1, 1.75], 'wspace': .32}); md = []
    for i, (k, c) in enumerate((('G', GRAY), ('R', BLUE))):
        v = [r['ms_tok'] for r in E if r['tag'].startswith('cap_'+k)]; m = np.median(v); md.append(m); a.plot([i-.21, i+.21], [m, m], color='k', lw=1.4); a.plot(i+np.linspace(-.13, .13, 6), v, 'o', color=c, ms=4.8, mec='w', mew=.6); a.text(i+.25, m, f'{m:.1f}', va='center'); print('Fig. 12', k, np.round(sorted(v), 1), 'median', round(m, 1))
    a.set_xticks([0, 1], ['Generic', 'Repacked']); a.set_xlim(-.5, 1.65); a.set_ylim(0, 118); a.set_yticks(range(0, 101, 20)); a.grid(axis='y'); a.set_ylabel('Replayed token (ms)'); a.set_title('(a) Replay, six runs each')
    for y, m in enumerate(md): x = hbar(b, y, (m, 34.6, 22.0), .5); b.text(x+3, y, f'{x:.0f} ms,  {1000/x:.1f} tokens/s', va='center')
    b.axvline(100, color='k', ls=(0, (4, 2.5)), lw=1); b.text(102, -.62, '10 tokens/s', va='center', fontsize=7.2); b.set_yticks([0, 1], ['Generic', 'Repacked']); b.tick_params(axis='y', length=0); b.set_ylim(1.45, -.85); b.set_xlim(0, 225); b.set_xticks(range(0, 201, 25)); b.grid(axis='x'); b.set_xlabel('Decode time per token (ms)'); b.set_title('(b) Replay floor plus measured S and M'); fig.legend(*CSM, ncol=3, loc='upper center', bbox_to_anchor=(.5, -.09), handlelength=2.2); save(fig, 12)

def fig13():
    fig, ax = plt.subplots(1, 2, figsize=(W, 1.6), sharey=True, gridspec_kw={'wspace': .05})
    for a, f, t in zip(ax, ('0235', '0447'), ('(a) Phone dozing, unplugged', '(b) Phone held awake, unplugged')):
        L = open(os.path.join(R, f'2026-09-19/bmoe_gtier/bmoe_gtier_ab_20260919_{f}/log.txt'), encoding='utf8', errors='replace').read(); Q = re.findall(r'=== (base|stack)_rep\S+ .*?BEFORE.*?wake=(\w+).*?\n.*?AFTER.*?wake=(\w+).*?compute ([\d.]+)', L); assert len(Q) == 24, len(Q)
        ST = re.findall(r'wake_start=(\w+)', L)
        for i, (k, w0, w1, c) in enumerate(Q, 1):
            out = f == '0447' and 'Dozing' in (ST[i-1], w1); col_ = GRAY if k == 'base' else BLUE; a.plot(i, 1000*float(c), 'o', ms=4.6, color=col_, mfc='w' if out else col_, mew=1.3 if out else 0)
            if out: a.annotate('excluded by\nthe awake rule', (i, 1000*float(c)), (i-1.2, 200), ha='center', va='center', color='#666', fontsize=7, arrowprops=dict(arrowstyle='-', color='#666', lw=.6, shrinkB=3))
        print('Fig. 13', t, 'without tier', sorted(round(1000*float(c)) for k, _, _, c in Q if k == 'base')); a.set_title(t); a.set_xticks([1, 6, 12, 18, 24]); a.set_ylim(0, 225); a.grid(axis='y'); a.set_xlabel('Run, in time order')
    ax[0].set_ylabel('Compute (ms per token)'); fig.legend([Line2D([], [], marker='o', ls='', color=c, ms=4.6, mew=0) for c in (GRAY, BLUE)], ['Engine without the GPU tier', 'Engine with the GPU tier'], ncol=2, loc='upper center', bbox_to_anchor=(.5, -.12), handletextpad=.3); save(fig, 13)

def fig14():
    F = (('Segmented LRU and\nselective prefetch', '2026-09-18/stack_summary'), ('Fixed slot arena', '2026-09-19/arena3_summary'), ('GPU expert tier', '2026-09-19/gtier_cap8_awake_summary'), ('Swap guard', '2026-09-18/swapguard_summary'), ('Dense weights mapped\nfrom the file', '2026-09-18/densemap_sensitivity')); fig, ax = plt.subplots(figsize=(W, 2.6)); sg = lambda v: f'{v:+.1f}'.replace('-', '−')
    for i, (l, f) in enumerate(F):
        if i % 2 == 0: ax.axhspan(i-.5, i+.5, color='#f6f6f6', lw=0, zorder=0)
        r = J(f+'.json')['results']
        for dy, k, c, m, s in ((-.26, 'compute_ms', DARK, 'o', 5.2), (0, 'stall_ms', ORANGE, 's', 5), (.26, 'mgmt_ms', '#4b97ea', 'D', 4.8)):
            d, e = r[k]['mean_diff'], r[k]['se']; ax.errorbar(d, i+dy, xerr=e, fmt=m, color=c, ms=s, mfc=c if r[k]['decisive'] else 'w', mew=1.2, lw=1.4); left = d < -2; ax.text(d+(-1 if left else 1)*(e+.75), i+dy, sg(d), ha='right' if left else 'left', va='center')
    ax.axvline(0, color='#555', lw=1); ax.set_yticks(range(5), [l for l, _ in F]); ax.tick_params(axis='y', length=0); ax.set_ylim(4.5, -.5); ax.set_xlim(-21, 31); ax.set_xticks(range(-20, 31, 10), ['−20', '−10', '0', '10', '20', '30']); ax.grid(axis='x'); ax.set_xlabel('Change in the term (ms per token, mean of paired differences ± SE); left is faster')
    ax.legend([Line2D([], [], marker=m, color=c, ls='', ms=5, mfc=f, mew=1.2) for m, c, f in (('o', DARK, DARK), ('s', ORANGE, ORANGE), ('D', '#4b97ea', '#4b97ea'), ('o', '#666', 'w'))], CSM[1]+['Open marker: not resolved'], ncol=4, loc='lower center', bbox_to_anchor=(.4, 1.0), handletextpad=.3); save(fig, 14)

if __name__ == '__main__':
    for n in [int(x) for x in sys.argv[1:]] or range(1, 15): globals()[f'fig{n}']()
