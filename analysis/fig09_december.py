"""Fig. 9: the December campaigns. Usage: python fig09_december.py [results/december folder] [output.png]"""
import csv, glob, os, re, sys
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', 'results', 'december')
OUT = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, '..', 'paper', 'figures', 'Figure_9.png')
plt.rcParams.update({'pdf.fonttype': 42, 'font.family': ['Arial', 'DejaVu Sans'], 'font.size': 8, 'axes.spines.top': False, 'axes.spines.right': False,
                     'axes.edgecolor': '#666', 'xtick.color': '#444', 'ytick.color': '#444'})
BLUE, ORANGE, LIGHT = '#1a5aad', '#f47535', '#86b8f2'

def load(session):
    d = {}
    for f in glob.glob(os.path.join(ROOT, session, '*.csv')):
        setup, prompt, rep = re.match(r'(\w+?)_(\w+)_rep(\d+)\.csv', os.path.basename(f)).groups()
        rows = list(csv.DictReader(l for l in open(f, encoding='utf8') if not l.startswith('#')))
        d[setup, prompt, int(rep)] = {c: np.mean([float(r[c]) for r in rows]) for c in ('wall_ms', 'compute_ms', 'stall_ms', 'mgmt_ms')}
    return d
d = {}
for s in ('bmoe_paper2_ablation_20261225_225328', 'bmoe_paper2_prompts_20261226_000023', 'bmoe_paper2_long_20261226_214517'):
    d.update(load(s))
fig, (a, b) = plt.subplots(1, 2, figsize=(6.3, 2.75), gridspec_kw={'width_ratios': [1.32, 1], 'wspace': .52})
setups = [('base', 'Base'), ('A', 'A: + pinning'), ('B', 'B: + larger cache'), ('C', 'C: + segmented LRU'), ('full', 'Full: + prefetch,\nselective adoption')]
for y, (s, _) in enumerate(setups):
    left = 0
    for c, col, tc in (('compute_ms', BLUE, 'w'), ('stall_ms', ORANGE, 'k'), ('mgmt_ms', LIGHT, 'k')):
        v = np.mean([d[s, 'essay', r][c] for r in range(1, 7)])
        a.barh(y, v, left=left, color=col, height=.62, edgecolor='w', linewidth=1); a.text(left+v/2, y, f'{v:.0f}', color=tc, ha='center', va='center')
        left += v
    a.text(left+4, y, f"{np.mean([1000/d[s, 'essay', r]['wall_ms'] for r in range(1, 7)]):.2f}", weight='bold', va='center')
a.set_yticks(range(5), [l for _, l in setups]); a.invert_yaxis(); a.set_xlim(0, 215); a.set_ylim(4.55, -.85)
a.text(209, -.62, 'tokens/s', color='#666', ha='right', fontsize=7.5); a.set_xlabel('Time per token (ms)'); a.tick_params(axis='y', length=0)
a.set_title('(a) Ablation, essay prompt', loc='left', fontsize=8.5); a.grid(axis='x', color='#e4e4e4'); a.set_axisbelow(True)
prompts = [('essay', 'Essay, 34', 6), ('code', 'Code, 52', 3), ('math', 'Math, 93', 3), ('hindi', 'Hindi, 153', 3), ('long500', 'Long, 525', 3), ('long2000', 'Long, 1,853', 3)]
for y, (p, _, n) in enumerate(prompts):
    t = np.array([[1000/d[s, p, r]['wall_ms'] for r in range(1, n+1)] for s in ('B', 'full')])
    b.plot(100*(t[1]/t[0]-1), [y]*n, 'o', color='#9ec9f7', ms=5, mew=0, label='One round' if y == 0 else None)
    m = 100*(t[1].mean()/t[0].mean()-1); b.plot([m, m], [y-.3, y+.3], color=BLUE, lw=2.6, solid_capstyle='butt', label='Mean' if y == 0 else None)
    print(f'{p}: Full against B {m:+.1f}%, rounds', np.round(100*(t[1]/t[0]-1), 1))
b.axvline(0, color='#666', lw=1); b.set_yticks(range(6), [l for _, l, _ in prompts]); b.set_ylim(5.6, -.9); b.set_xlim(-5, 15)
b.set_xlabel('Decode rate, Full against B (%)'); b.set_ylabel('Prompt and its length (tokens)'); b.tick_params(axis='y', length=0)
b.set_title('(b) Other prompts', loc='left', fontsize=8.5); b.grid(axis='x', color='#e4e4e4'); b.set_axisbelow(True)
h = [plt.Rectangle((0, 0), 1, 1, color=c) for c in (BLUE, ORANGE, LIGHT)]
a.legend(h, ['Compute', 'I/O stall', 'Cache management'], ncol=3, frameon=False, loc='upper center', bbox_to_anchor=(.42, -.2), columnspacing=1.2, handlelength=1.2)
from matplotlib.lines import Line2D
b.legend([Line2D([], [], marker='o', color='#9ec9f7', ls='', ms=5, mew=0), Line2D([], [], marker='|', color=BLUE, ls='', ms=9, mew=2.6)], ['One round', 'Mean'], ncol=2, frameon=False, loc='upper center', bbox_to_anchor=(.5, -.2), handlelength=.8)
fig.savefig(OUT, dpi=1000, bbox_inches='tight', pad_inches=.03); fig.savefig(OUT[:-4]+'.pdf', bbox_inches='tight', pad_inches=.03); print('wrote', OUT)
