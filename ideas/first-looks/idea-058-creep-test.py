# Idea 58 first test: does accepting changes that are "not worse" add up to getting worse? (non-inferiority creep, measured)
# Data: the commit history of the chess engine Stockfish (GitHub official-stockfish/Stockfish, commit a7af0dc, messages only)
# and its wiki table of fixed-length regression tests (Regression-Tests.md). Same parsing as ideas/first-looks/idea-055-loop-ledger-test.py.
# The project accepts two kinds of change after a long sequential test: gains (must look better) and simplifications
# (must look not worse than a small margin; test bounds with an upper bound of at most 1.0).
# WRITTEN BEFORE THE RUN (19 Dec 2026, about 20:10 PT). The split into gains and simplifications per interval had not been looked at.
# Unit: one interval between two consecutive regression tests against the same release (275). Truth: the measured change in rating.
# Model: measured = a * (sum of recorded gains of changes tested as gains) + b * (number of accepted simplifications) + noise, no intercept.
# P1 (creep): b is negative, 95% interval by bootstrap over intervals excluding zero: each accepted simplification costs rating.
# P2 (shrinkage): a lies between 0.2 and 0.7: a recorded gain is worth that fraction of itself.
# P3 (out of sample): fitted on intervals ending before 2020, the model's predicted total progress for intervals from 2020 on is
#     within 30 percent of the measured total.
# Stated in advance: the two kinds of change come in similar numbers in most intervals, so a and b may be hard to tell apart;
# opening books and time controls differ between periods; rating differences against one release shrink as the gap grows.
import re, subprocess, sys, html, math
import numpy as np, pandas as pd
repo, wiki = sys.argv[1], sys.argv[2]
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
    rows.append(dict(i=i, date=ad, subj=subj.strip(), ltc=ltc[3] if ltc else np.nan, gain=bool(ltc and ltc[2] > 1.0), simp=bool(ltc and ltc[2] <= 1.0)))
c = pd.DataFrame(rows); print('changes tested as gains', int(c.gain.sum()), '| accepted simplifications', int(c.simp.sum()), '| mean recorded estimate of a simplification %.2f' % c[c.simp].ltc.mean())
txt = open(wiki + '/Regression-Tests.md', encoding='utf-8', errors='replace').read(); reg = []
for line in txt.splitlines():
    if not line.startswith('| 20'): continue
    cells = line.split('|'); date = html.unescape(cells[1]).replace('\u2011', '-').strip()
    mb = re.search(r'vs \[([^\]]+)\]', cells[2]); mt = re.search(r'Bench: \d+`<br>(.*?)<br>', cells[2]); me = re.search(r'Elo: \[(-?[\d.]+)\]', cells[3]) if len(cells) > 3 else None
    if mb and mt and me: reg.append(dict(date=date, base=mb.group(1), title=html.unescape(mt.group(1)).strip(), elo=float(me.group(1))))
r = pd.DataFrame(reg); cd = pd.to_datetime(c.date); bytitle = {}
for i, s, d in zip(c.i, c.subj, cd): bytitle.setdefault(s, []).append((d, i))
def match(title, date):
    t = pd.Timestamp(date); cand = [(abs((t - d).days), i) for d, i in bytitle.get(title, []) if -3 <= (t - d).days <= 45]
    return min(cand)[1] if cand else np.nan
r['ci'] = [match(t, d) for t, d in zip(r.title, r.date)]; r = r.dropna(subset=['ci']); iv = []
for base, g in r.groupby('base', sort=False):
    g = g.sort_values('ci')
    for a, b in zip(g.itertuples(), g.iloc[1:].itertuples()):
        if b.ci <= a.ci: continue
        seg = c[(c.i > a.ci) & (c.i <= b.ci)]
        iv.append(dict(end=b.date, measured=b.elo - a.elo, G=seg[seg.gain].ltc.sum(), S=int(seg.simp.sum()), nG=int(seg.gain.sum())))
v = pd.DataFrame(iv); v['year'] = v.end.str[:4].astype(int)
print('intervals', len(v), '| measured total %.1f | recorded gains total %.1f | simplifications %d | correlation between the two predictors %.2f' % (v.measured.sum(), v.G.sum(), v.S.sum(), np.corrcoef(v.G, v.S)[0, 1]))
def fit(d):
    X = d[['G', 'S']].values; b, *_ = np.linalg.lstsq(X, d.measured.values, rcond=None); return b
a, b = fit(v); rng = np.random.default_rng(1); bs = np.array([fit(v.iloc[rng.integers(0, len(v), len(v))]) for _ in range(5000)])
alo, ahi = np.percentile(bs[:, 0], [2.5, 97.5]); blo, bhi = np.percentile(bs[:, 1], [2.5, 97.5])
print(f'a (worth of one recorded rating point) = {a:.3f} (95% {alo:.3f} to {ahi:.3f})'); print(f'b (rating change per accepted simplification) = {b:+.3f} (95% {blo:+.3f} to {bhi:+.3f})')
print('P1 creep (b below zero, interval excludes zero):', 'MET' if bhi < 0 else 'NOT MET'); print('P2 shrinkage (a between 0.2 and 0.7):', 'MET' if 0.2 <= a <= 0.7 else 'NOT MET')
tr, te = v[v.year < 2020], v[v.year >= 2020]; a1, b1 = fit(tr); pred = (a1 * te.G + b1 * te.S).sum()
print(f'fit before 2020: a = {a1:.3f}, b = {b1:+.3f} ({len(tr)} intervals); from 2020: predicted {pred:.1f}, measured {te.measured.sum():.1f}, ratio {pred/te.measured.sum():.2f} ({len(te)} intervals)')
print('P3 out of sample (within 30 percent):', 'MET' if abs(pred / te.measured.sum() - 1) <= 0.30 else 'NOT MET')
print('== for the record')
a0 = (v.G * v.measured).sum() / (v.G ** 2).sum(); print('gains alone, no simplification term: a = %.3f' % a0)
print('implied total cost of simplifications at the fitted b: %.1f rating points over %d simplifications; implied worth of the gains: %.1f' % (b * v.S.sum(), v.S.sum(), a * v.G.sum()))
