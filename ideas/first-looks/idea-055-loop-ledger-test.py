# Idea 55 first test: how much of a propose-test-accept loop's recorded progress is real?
# Data: the commit history of the chess engine Stockfish (GitHub official-stockfish/Stockfish, commit a7af0dc, messages only),
# whose accepted changes carry the results of the sequential tests they passed, and the project's wiki page of
# fixed-length regression tests of the development version against the last release (Regression-Tests.md).
# WRITTEN BEFORE THE RUN (19 Dec 2026, about 17:18 PT), after reading only the formats of both sources.
# CORRECTION: the first run matched regression tests to commits by title alone; repeated titles put some tests on the wrong
# commit, so intervals overlapped and changes were counted more than once (3,088 counted against 1,918 that exist).
# The matching now also requires the commit date to agree with the test date. Predictions and everything else are unchanged.
# The first run's output is kept beside this file. This is the second run.
# A change's recorded gain is the Elo point estimate of its long-time-control test, from wins, losses and draws.
# Truth is the change in the regression-test Elo (1 thread) between two consecutive regression tests against the same release;
# each regression test is matched to its commit by the commit title printed in the table.
# P1 (inflation): summed over all matched intervals, the recorded gains of all accepted changes that carry a long-time-control
#     test are at least 1.5 times the progress the regression tests measured.
# P2 (harder to find): among changes tested as gains, the mean recorded gain is lower in the later half of the record than in
#     the earlier half, 95% interval of the difference excluding zero.
# P3 (concentration): the top tenth of authors account for at least half of the summed recorded gain.
# P4 (shrinkage on retest): among changes tested as gains with both tests, the short-time-control estimate is larger on
#     average than the long-time-control estimate, interval excluding zero.
# Known problems, stated in advance: opening books and time controls changed over the years and were not always the same
# in the two kinds of test; Elo differences against one fixed release shrink as the gap grows; only accepted changes are recorded.
import re, subprocess, sys, html, math
import numpy as np, pandas as pd
repo, wiki = sys.argv[1], sys.argv[2]
raw = subprocess.run(['git', '-C', repo, 'log', '--first-parent', '--reverse', '--date=short', '--format=%H%x1f%an%x1f%ad%x1f%s%x1f%B%x1e'], capture_output=True, text=True, errors='replace').stdout
rx = re.compile(r'LLR:\s*(-?[\d.]+)\s*\((-?[\d.]+)\s*,\s*(-?[\d.]+)\)\s*[<\[{]\s*(-?[\d.]+)\s*,\s*(-?[\d.]+)\s*[>\]}]\s*\n\s*Total:\s*(\d+)\s*W:\s*(\d+)\s*L:\s*(\d+)\s*D:\s*(\d+)', re.I)
def elo(w, l, d):
    n = w + l + d; s = (w + d / 2) / n
    return -400 * math.log10(1 / s - 1) if 0 < s < 1 else float('nan')
rows = []
for i, rec in enumerate([r for r in raw.split('\x1e') if r.strip()]):
    h, an, ad, subj, body = rec.strip('\n').split('\x1f', 4)
    tests = []
    for k, m in enumerate(rx.finditer(body)):
        pre = body[max(0, m.start() - 140):m.start()].lower(); pre = pre[pre.rfind('total:') + 1:] if 'total:' in pre else pre
        lab = None
        for key, name in (('vltc', 'VLTC'), ('smp', 'SMP'), ('threads', 'SMP'), ('ltc', 'LTC'), ('long', 'LTC'), ('stc', 'STC'), ('short', 'STC')):
            if key in pre: lab = name; break
        if lab is None: lab = 'STC' if k == 0 else ('LTC' if k == 1 else 'OTHER')
        llr, e0, e1 = float(m.group(1)), float(m.group(4)), float(m.group(5)); w, l, d = int(m.group(7)), int(m.group(8)), int(m.group(9))
        tests.append(dict(lab=lab, llr=llr, e1=e1, n=w + l + d, elo=elo(w, l, d)))
    ltc = next((t for t in tests if t['lab'] == 'LTC' and t['llr'] > 0), None); stc = next((t for t in tests if t['lab'] == 'STC' and t['llr'] > 0), None)
    rows.append(dict(i=i, h=h, author=an, date=ad, subj=subj.strip(), ltc=ltc['elo'] if ltc else np.nan, stc=stc['elo'] if stc else np.nan,
                     gain=bool(ltc and ltc['e1'] > 1.0), ltc_n=ltc['n'] if ltc else 0))
c = pd.DataFrame(rows); c['year'] = c.date.str[:4].astype(int)
print('commits', len(c), '| with a passed long-time-control test', int(c.ltc.notna().sum()), '| of which tested as gains', int((c.ltc.notna() & c.gain).sum()), '| with both tests', int((c.ltc.notna() & c.stc.notna()).sum()))
# regression table
txt = open(wiki + '/Regression-Tests.md', encoding='utf-8', errors='replace').read(); reg = []
for line in txt.splitlines():
    if not line.startswith('| 20'): continue
    cells = line.split('|'); date = html.unescape(cells[1]).replace('\u2011', '-').strip()
    mb = re.search(r'vs \[([^\]]+)\]', cells[2]); mt = re.search(r'Bench: \d+`<br>(.*?)<br>', cells[2]); me = re.search(r'Elo: \[(-?[\d.]+)\]', cells[3]) if len(cells) > 3 else None
    if mb and mt and me: reg.append(dict(date=date, base=mb.group(1), title=html.unescape(mt.group(1)).strip(), elo=float(me.group(1))))
r = pd.DataFrame(reg); cd = pd.to_datetime(c.date); bytitle = {}
for i, s, d in zip(c.i, c.subj, cd): bytitle.setdefault(s, []).append((d, i))
def match(title, date):   # the commit with this title dated closest before the regression test (at most 45 days before, 3 after)
    t = pd.Timestamp(date); cand = [(abs((t - d).days), i) for d, i in bytitle.get(title, []) if -3 <= (t - d).days <= 45]
    return min(cand)[1] if cand else np.nan
r['ci'] = [match(t, d) for t, d in zip(r.title, r.date)]; print('regression tests', len(r), '| matched to a commit by title and date', int(r.ci.notna().sum()))
r = r.dropna(subset=['ci']).sort_values('ci'); iv = []
for base, g in r.groupby('base', sort=False):
    g = g.sort_values('ci')
    for a, b in zip(g.itertuples(), g.iloc[1:].itertuples()):
        if b.ci <= a.ci: continue
        seg = c[(c.i > a.ci) & (c.i <= b.ci)]
        iv.append(dict(base=base, start=a.date, end=b.date, measured=b.elo - a.elo, rec_all=seg.ltc.sum(), rec_gain=seg[seg.gain].ltc.sum(), n_ltc=int(seg.ltc.notna().sum()), commits=len(seg)))
v = pd.DataFrame(iv); print('overlap check: changes counted', int(v.n_ltc.sum()), 'of', int(c.ltc.notna().sum()), 'that exist')
print('intervals', len(v), 'from', v.start.min(), 'to', v.end.max(), '| changes with a long test inside them', int(v.n_ltc.sum()))
rng = np.random.default_rng(1)
def ratio(col):
    val = v[col].sum() / v.measured.sum(); bs = []
    for _ in range(5000):
        s = v.iloc[rng.integers(0, len(v), len(v))]; bs.append(s[col].sum() / s.measured.sum())
    return val, np.percentile(bs, 2.5), np.percentile(bs, 97.5)
print(f'measured progress, summed: {v.measured.sum():.1f} Elo | recorded gains, all tested changes: {v.rec_all.sum():.1f} | changes tested as gains only: {v.rec_gain.sum():.1f}')
ra = ratio('rec_all'); rg = ratio('rec_gain')
print(f'P1 recorded / measured, all tested changes: {ra[0]:.2f} (95% {ra[1]:.2f} to {ra[2]:.2f}):', 'MET' if ra[0] >= 1.5 else 'NOT MET')
print(f'   recorded / measured, changes tested as gains only: {rg[0]:.2f} (95% {rg[1]:.2f} to {rg[2]:.2f})')
v['era'] = v.end.str[:4].astype(int); e = v.groupby(pd.cut(v.era, [2012, 2016, 2020, 2023, 2027], labels=['2013-16', '2017-20', '2021-23', '2024-26']), observed=True)[['measured', 'rec_all', 'rec_gain', 'n_ltc']].sum()
e['ratio_all'] = e.rec_all / e.measured; print(e.round(2).to_string())
g = c[c.ltc.notna() & c.gain].copy(); half = g.i.median(); early, late = g[g.i <= half].ltc.values, g[g.i > half].ltc.values
bs = [rng.choice(late, len(late)).mean() - rng.choice(early, len(early)).mean() for _ in range(5000)]
print(f'P2 mean recorded gain, earlier half {early.mean():.2f} (to {g[g.i <= half].date.max()}), later half {late.mean():.2f}; later minus earlier {late.mean()-early.mean():+.2f} (95% {np.percentile(bs,2.5):+.2f} to {np.percentile(bs,97.5):+.2f}):', 'MET' if np.percentile(bs, 97.5) < 0 else 'NOT MET')
a = g.groupby('author').ltc.sum().sort_values(ascending=False); k = max(1, int(round(len(a) * 0.1)))
print(f'P3 authors of changes tested as gains: {len(a)}; top tenth ({k}) hold {100*a.iloc[:k].sum()/a.sum():.1f}% of the summed recorded gain:', 'MET' if a.iloc[:k].sum() / a.sum() >= 0.5 else 'NOT MET')
b = c[c.ltc.notna() & c.stc.notna() & c.gain]; dd = (b.stc - b.ltc).values; bs = [rng.choice(dd, len(dd)).mean() for _ in range(5000)]
print(f'P4 short minus long estimate, {len(dd)} changes: {dd.mean():+.2f} (95% {np.percentile(bs,2.5):+.2f} to {np.percentile(bs,97.5):+.2f}); means {b.stc.mean():.2f} and {b.ltc.mean():.2f}:', 'MET' if np.percentile(bs, 2.5) > 0 else 'NOT MET')
print('== by year, for the record: changes tested as gains, their mean recorded gain, distinct authors of any commit')
y = g.groupby('year').ltc.agg(['size', 'mean']).join(c.groupby('year').author.nunique().rename('authors')); print(y.round(2).T.to_string())
