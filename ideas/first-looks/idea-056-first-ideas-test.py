# Idea 56 first test: do a contributor's first accepted ideas beat their later ones? (the "random impact rule" with a physical yardstick)
# Data: commit history of the chess engine Stockfish (GitHub official-stockfish/Stockfish, commit a7af0dc, messages only).
# An accepted idea's size is the Elo point estimate of the long-time-control test it passed, for changes tested as gains (1,019).
# Because gains have shrunk for everyone over the years, each gain is divided by the mean gain of its calendar year.
# WRITTEN BEFORE THE RUN (19 Dec 2026, about 18:15 PT). Nothing about authors' sequences had been looked at. Run once.
# P1: for authors with at least 3 accepted gains, the first accepted gain is larger than the mean of their later ones
#     (mean within-author difference above zero, 95% interval by bootstrap over authors excluding zero).
# P2: for authors with at least 5 accepted gains, their largest gain comes early: its position, from 0 (first) to 1 (last),
#     averages below 0.5 with the interval excluding 0.5. The random impact rule predicts 0.5.
# P3: within authors, the normalised gain falls with the logarithm of the gain's rank in the author's sequence
#     (slope below zero, interval excluding zero).
# Stated in advance: only accepted ideas are recorded; early commits may carry the maintainer's name, not the proposer's;
# every recorded gain is inflated by selection, but equally for first and later ones as far as is known.
import re, subprocess, sys, math
import numpy as np, pandas as pd
repo = sys.argv[1]
raw = subprocess.run(['git', '-C', repo, 'log', '--first-parent', '--reverse', '--date=short', '--format=%H%x1f%an%x1f%ad%x1f%s%x1f%B%x1e'], capture_output=True, text=True, errors='replace').stdout
rx = re.compile(r'LLR:\s*(-?[\d.]+)\s*\((-?[\d.]+)\s*,\s*(-?[\d.]+)\)\s*[<\[{]\s*(-?[\d.]+)\s*,\s*(-?[\d.]+)\s*[>\]}]\s*\n\s*Total:\s*(\d+)\s*W:\s*(\d+)\s*L:\s*(\d+)\s*D:\s*(\d+)', re.I)
def elo(w, l, d):
    s = (w + d / 2) / (w + l + d); return -400 * math.log10(1 / s - 1) if 0 < s < 1 else float('nan')
rows = []
for i, rec in enumerate([r for r in raw.split('\x1e') if r.strip()]):
    h, an, ad, subj, body = rec.strip('\n').split('\x1f', 4); tests = []
    for k, m in enumerate(rx.finditer(body)):
        pre = body[max(0, m.start() - 140):m.start()].lower(); pre = pre[pre.rfind('total:') + 1:] if 'total:' in pre else pre
        lab = None
        for key, name in (('vltc', 'VLTC'), ('smp', 'SMP'), ('threads', 'SMP'), ('ltc', 'LTC'), ('long', 'LTC'), ('stc', 'STC'), ('short', 'STC')):
            if key in pre: lab = name; break
        if lab is None: lab = 'STC' if k == 0 else ('LTC' if k == 1 else 'OTHER')
        tests.append((lab, float(m.group(1)), float(m.group(5)), elo(int(m.group(7)), int(m.group(8)), int(m.group(9)))))
    ltc = next((t for t in tests if t[0] == 'LTC' and t[1] > 0), None)
    if ltc and ltc[2] > 1.0 and not math.isnan(ltc[3]): rows.append(dict(i=i, author=an.strip(), year=int(ad[:4]), elo=ltc[3]))
g = pd.DataFrame(rows).sort_values('i'); g['norm'] = g.elo / g.groupby('year').elo.transform('mean')
g['rank'] = g.groupby('author').cumcount() + 1; g['n'] = g.groupby('author').elo.transform('size')
print('accepted gains', len(g), 'authors', g.author.nunique(), '| authors with 3+ gains', int((g.groupby('author').size() >= 3).sum()), '| with 5+', int((g.groupby('author').size() >= 5).sum()), '| with exactly 1', int((g.groupby('author').size() == 1).sum()))
rng = np.random.default_rng(1)
def boot(vals, f=np.mean, reps=5000):
    vals = np.asarray(vals); bs = [f(vals[rng.integers(0, len(vals), len(vals))]) for _ in range(reps)]; return np.percentile(bs, 2.5), np.percentile(bs, 97.5)
a3 = g[g.n >= 3]; d1 = a3.groupby('author').apply(lambda s: s.norm.iloc[0] - s.norm.iloc[1:].mean(), include_groups=False).values
lo, hi = boot(d1); print(f'P1 first minus later (normalised gain), {len(d1)} authors: {d1.mean():+.3f} (95% {lo:+.3f} to {hi:+.3f}); mean first {a3[a3["rank"]==1].norm.mean():.3f}, mean later {a3[a3["rank"]>1].norm.mean():.3f}:', 'MET' if lo > 0 else 'NOT MET')
a5 = g[g.n >= 5]; pos = a5.groupby('author').apply(lambda s: (int(np.argmax(s.norm.values))) / (len(s) - 1), include_groups=False).values
lo, hi = boot(pos); print(f'P2 position of the largest gain, {len(pos)} authors: mean {pos.mean():.3f} (95% {lo:.3f} to {hi:.3f}); random impact rule says 0.5:', 'MET' if hi < 0.5 else 'NOT MET')
w = g[g.n >= 3].copy(); w['lr'] = np.log(w['rank']); w['y'] = w.norm - w.groupby('author').norm.transform('mean'); w['x'] = w.lr - w.groupby('author').lr.transform('mean')
slope = (w.x * w.y).sum() / (w.x ** 2).sum(); auth = w.author.unique(); grp = {k: v for k, v in w.groupby('author')[['x', 'y']]}; bs = []
for _ in range(3000):
    s = pd.concat([grp[k] for k in rng.choice(auth, len(auth))]); bs.append((s.x * s.y).sum() / (s.x ** 2).sum())
print(f'P3 within-author slope of normalised gain on log rank: {slope:+.3f} (95% {np.percentile(bs,2.5):+.3f} to {np.percentile(bs,97.5):+.3f}):', 'MET' if np.percentile(bs, 97.5) < 0 else 'NOT MET')
print('== for the record: mean normalised gain by rank in the author sequence (authors with 3+ gains)')
w2 = g[g.n >= 3].copy(); w2['bin'] = pd.cut(w2['rank'], [0, 1, 2, 3, 5, 10, 20, 1000], labels=['1st', '2nd', '3rd', '4-5', '6-10', '11-20', '21+'])
print(w2.groupby('bin', observed=True).norm.agg(['size', 'mean']).round(3).T.to_string())
print('authors with exactly one accepted gain: mean normalised gain %.3f (n=%d); all first gains: %.3f (n=%d)' % (g[g.n == 1].norm.mean(), int((g.n == 1).sum()), g[g['rank'] == 1].norm.mean(), int((g['rank'] == 1).sum())))
