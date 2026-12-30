# Idea 84, first look (30 Dec 2026): when a paper is revised, does its title change, and does the claim in it get weaker?
# WRITTEN BEFORE THE RUN (30 Dec 2026, about 10:20 PT). Run once. Data: arXiv's public query interface.
# Prompted by the day's Epic result: a first draft titled "Room-Temperature Superconductivity at 298 K" was published as
# "Evidence for superconductivity above 270 K". How common is that?
# Sample: the first 1,000 papers listed in quant-ph submitted from 1 October 2024, in order of submission (old enough to have been
# revised and published). For each paper with more than one version, the title of version 1 and the title of the latest version.
# Only titles and the journal-reference field are read. No author names are read or printed.
#   CHANGED : the two titles differ after lower-casing and removing punctuation, TeX marks and spacing.
#   STRONG words (fixed before the run): first, novel, new, universal, optimal, exact, exactly, record, breakthrough, unconditional,
#     proof, prove, proves, proven, demonstration, observation, exponential, advantage, supremacy, arbitrary, always, general,
#     complete, solves, solving, beyond, unprecedented, perfect, robust, efficient, fast, scalable, room-temperature, high-fidelity.
#   HEDGE words (fixed before the run): towards, toward, evidence, possible, candidate, approximate, approximately, nearly, near,
#     partial, bounds, limits, signatures, hints, conditional, heuristic, restricted, limited, preliminary, some, certain, can, may,
#     and a question mark.
#   A title's score is its count of STRONG words minus its count of HEDGE words. SHRANK: the latest title scores lower than
#   version 1. GREW: higher. LEVEL: the same.
#   T1 (probability 70%): among papers with two or more versions, the title CHANGED in at least 10 in 100.
#   T2 (probability 60%): among changed titles, SHRANK outnumbers GREW.
#   T3 (probability 55%): among papers with two or more versions, those with a journal reference changed title more often than
#     those without.
#   T4 (probability 50%): among changed titles, the latest title is longer on average, in words, than version 1.
#   SINK: if fewer than 3 in 100 revised papers changed title, the question is too rare to study this way.
# Known limits, stated first: the word lists are crude and were not tuned; a change can be an editor's, not the authors';
# the latest arXiv version is not always the published one; one field, one window of about ten days; a journal reference is
# typed by the authors and often missing for published papers.
import re, time, math, urllib.request, urllib.parse, sys
sys.path.insert(0, __import__('os').path.dirname(__file__))
from _arxiv_common import fetch
STRONG = 'first novel new universal optimal exact exactly record breakthrough unconditional proof prove proves proven demonstration observation exponential advantage supremacy arbitrary always general complete solves solving beyond unprecedented perfect robust efficient fast scalable room-temperature high-fidelity'.split()
HEDGE = 'towards toward evidence possible candidate approximate approximately nearly near partial bounds limits signatures hints conditional heuristic restricted limited preliminary some certain can may'.split()
def clean(t): return re.sub(r'\s+', ' ', re.sub(r'[^a-z0-9 ]', ' ', re.sub(r'\\[a-zA-Z]+|[${}]', ' ', t.lower()))).strip()
def words(t): return re.findall(r'[a-z0-9]+(?:-[a-z0-9]+)*', re.sub(r'\\[a-zA-Z]+|[${}]', ' ', t.lower()))
def score(t):
    w = words(t); return sum(w.count(x) for x in STRONG) - sum(w.count(x) for x in HEDGE) - t.count('?')
def pick(e):
    i = re.search(r'<id>http://arxiv.org/abs/([^<]+?)v(\d+)</id>', e); t = re.sub(r'\s+', ' ', re.search(r'<title>(.*?)</title>', e, re.S).group(1)).strip()
    return i.group(1), int(i.group(2)), t, bool(re.search(r'<arxiv:journal_ref', e))
tot, rows = fetch('cat:quant-ph AND submittedDate:[202410010000 TO 202412312359]', 0, 1000, pick); n = len(rows)
rev = [r for r in rows if r[1] >= 2]
def first_titles(ids):
    out = {}
    for k in range(0, len(ids), 100):
        url = 'https://export.arxiv.org/api/query?' + urllib.parse.urlencode({'id_list': ','.join(i + 'v1' for i in ids[k:k + 100]), 'max_results': 100})
        for attempt in range(6):
            try:
                x = urllib.request.urlopen(url, timeout=120).read().decode(); ents = x.split('<entry>')[1:]
                if ents: break
            except Exception: pass
            time.sleep(10)
        else: raise SystemExit('no answer for version 1 titles')
        for e in ents:
            i = re.search(r'<id>http://arxiv.org/abs/([^<]+?)v1</id>', e)
            if i: out[i.group(1)] = re.sub(r'\s+', ' ', re.search(r'<title>(.*?)</title>', e, re.S).group(1)).strip()
        time.sleep(3.2)
    return out
v1 = first_titles([r[0] for r in rev]); got = [r for r in rev if r[0] in v1]
ch = [(r, v1[r[0]]) for r in got if clean(v1[r[0]]) != clean(r[2])]
sh = sum(score(r[2]) < score(a) for r, a in ch); gr = sum(score(r[2]) > score(a) for r, a in ch); lv = len(ch) - sh - gr
jr = [r for r in got if r[3]]; nj = [r for r in got if not r[3]]; chid = {r[0] for r, a in ch}
cj = sum(r[0] in chid for r in jr); cn = sum(r[0] in chid for r in nj)
lw = sum(len(words(r[2])) for r, a in ch) / max(len(ch), 1); fw = sum(len(words(a)) for r, a in ch) / max(len(ch), 1)
p = len(ch) / max(len(got), 1); se = math.sqrt(p * (1 - p) / max(len(got), 1))
print('quant-ph, from 1 October 2024: %d papers listed in the window, first %d read (last one submitted in paper id %s)' % (tot, n, rows[-1][0]))
print('with two or more versions: %d of %d (%.1f%%); version 1 title obtained for %d' % (len(rev), n, 100 * len(rev) / n, len(got)))
print('title CHANGED: %d of %d (%.1f%%, 95%% %.1f to %.1f)' % (len(ch), len(got), 100 * p, 100 * (p - 1.96 * se), 100 * (p + 1.96 * se)))
print('among changed: SHRANK %d, GREW %d, LEVEL %d' % (sh, gr, lv))
print('with a journal reference: %d of %d changed (%.1f%%); without: %d of %d (%.1f%%)' % (cj, len(jr), 100 * cj / max(len(jr), 1), cn, len(nj), 100 * cn / max(len(nj), 1)))
print('mean title length among changed, in words: version 1 %.2f, latest %.2f' % (fw, lw))
print('T1 changed in at least 10 in 100 revised papers:', 'MET' if p >= 0.10 else 'NOT MET')
print('T2 SHRANK outnumbers GREW:', 'MET' if sh > gr else 'NOT MET')
print('T3 journal-reference papers changed more often:', 'MET' if cj / max(len(jr), 1) > cn / max(len(nj), 1) else 'NOT MET')
print('T4 latest title longer on average:', 'MET' if lw > fw else 'NOT MET')
print('SINK (under 3 in 100 changed):', 'SINKS' if p < 0.03 else 'does not sink')
print('which words went, among changed titles (count in version 1 -> count in latest), for words seen at least 3 times:')
for x in STRONG + HEDGE:
    a = sum(words(t1).count(x) for r, t1 in ch); b = sum(words(r[2]).count(x) for r, t1 in ch)
    if a + b >= 3: print('  %s: %d -> %d' % (x, a, b))
print('six changed pairs with the largest fall in score (version 1 => latest):')
for r, a in sorted(ch, key=lambda q: score(q[0][2]) - score(q[1]))[:6]: print('  [%+d] %s  =>  %s' % (score(r[2]) - score(a), a[:110], r[2][:110]))
