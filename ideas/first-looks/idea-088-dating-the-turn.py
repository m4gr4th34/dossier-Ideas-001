# Idea 88 (31 Dec 2026): in which month of 2026 did quantum physics papers start saying an AI tool helped make them?
# WRITTEN BEFORE ANY PAPER OF THIS LOOK WAS FETCHED (31 Dec 2026, 07:46 PT). One run, one reading, by the AI drafter.
# Known before writing: idea 77's second look found such statements in 8 of 120 quant-ph papers drawn from December 2025
# and 58 of 120 from December 2026; a tracker's report (seen as a search excerpt) of 4 percent of mathematics preprints in
# April 2026 and 25 percent in August. Not known: anything about the months between for quantum physics.
#
# Step 1 ("fetch"): for each month from January to November 2026, list the quant-ph papers first submitted in it, draw 30
#   with a fixed seed (88), fetch each paper's source text from arXiv's export site (one request every 6.5 seconds) and keep,
#   in a scratch file OUTSIDE the repository, up to two passages around a tool word that match a net for declaration-like
#   wording (DECL in _fulltext_common.py). The net was tried on made-up sentences and on idea 77's 73 labelled papers before this run: it
#   caught 65 of the 66 papers labelled D there and flagged 3 of the 7 others.
# Step 2: the drafter reads the kept passages of each flagged paper once and labels the paper as in idea 77:
#     D the authors say an AI tool helped make this paper; M a language model or AI agent is the method or subject only;
#     N the authors state none was used; O anything else. Papers the net does not flag are counted as not D without reading.
# Step 3 ("score"): count D by month.
#   T1 (probability 60%): the first month with at least 6 D of 30 (20 percent) is June, July, August or September 2026.
#   T2 (65%): April 2026 has at most 3 D of 30.
#   T3 (50%): August 2026 has at least 8 D of 30 (about the 25 percent reported for mathematics that month).
#   T4 (70%): November 2026 has at least 9 D of 30.
#   T5 (70%): July to November together (150 papers) hold at least three times as many D as January to May together (150).
#   SINK: November 2026 has fewer than 5 D of 30. Then December's 58 of 120 stands alone and this draw dates nothing.
# NOTE, 31 Dec 2026, 07:59 PT, before any paper was read or saved: the first start hung on the first paper, because the net's
#   pattern was slow on a whole TeX file. It was stopped after ten minutes with nothing kept. The pattern's word gap was made
#   unambiguous and the net is now applied to short windows around tool words, the form in which it had been tried on idea
#   77's labelled papers. The guesses above were not changed.
# Known limits: 30 papers a month is a coarse ruler (a true share of 25 percent can show as anything from about 10 to 40);
#   one reader, the AI that proposed the idea, who sees each paper's month; the net misses statements that use none of its
#   words; what authors declare is not what they did, and a disclosure rule can move the count without any change in use.
import re, sys, os, json, time, random
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from _fulltext_common import ABS, TOOL, DECL, fetch_text, windows_with_decl
SAMPLE = os.path.join(HERE, 'idea-088-monthly-sample.json'); LAB = os.path.join(HERE, 'idea-088-labels.txt')
SCRATCH = '/tmp/idea088-passages.txt'; N = 30; PACE = 6.5
MONTHS = ['2026%02d' % m for m in range(1, 12)]
LAST = {'01': 31, '02': 28, '03': 31, '04': 30, '05': 31, '06': 30, '07': 31, '08': 31, '09': 30, '10': 31, '11': 30}
def listing(ym):
    from _arxiv_common import month
    def pick(e):
        i = re.search(r'<id>http://arxiv.org/abs/([^<]+?)v\d+</id>', e).group(1); s = re.search(r'<summary>(.*?)</summary>', e, re.S)
        return i, bool(ABS.search(s.group(1) if s else ''))
    q = 'cat:quant-ph AND submittedDate:[%s010000 TO %s%02d2359]' % (ym, ym, LAST[ym[4:]])
    for attempt in range(8):
        try: tot, got = month(q, pick); break
        except SystemExit: print('  the interface gave no answer; waiting 90 s', flush=True); time.sleep(90)
    else: raise SystemExit('listing failed for ' + ym)
    got = sorted(set(got)); return tot, len(got), random.Random(88).sample(got, N)
if sys.argv[1:2] == ['fetch']:
    res = json.load(open(SAMPLE)) if os.path.exists(SAMPLE) else {}
    for ym in MONTHS:
        if ym in res: continue
        tot, nl, drawn = listing(ym); rows = []; scratch = open(SCRATCH, 'a')
        for k, (i, a) in enumerate(drawn, 1):
            kind, t = fetch_text(i); nt, ps = windows_with_decl(t) if t else (0, [])
            rows.append([i, a, kind, len(t), nt, len(ps)])
            if ps:
                scratch.write('\n=== %s #%d %s abstract-phrase=%s net-passages=%d\n' % (ym, k, i, a, len(ps)))
                for s_ in ps[:2]: scratch.write('  ~ ' + s_ + '\n')
                scratch.flush()
            time.sleep(PACE)
        res[ym] = {'listed': nl, 'reported': tot, 'rows': rows}; json.dump(res, open(SAMPLE, 'w'), indent=0)
        print('%s: interface reports %d, listed %d, drawn %d; text read for %d; with a tool word %d; flagged by the net %d; with a first-look phrase in the abstract %d' % (
            ym, tot, nl, len(rows), sum(1 for r in rows if r[3] > 2000), sum(1 for r in rows if r[4]), sum(1 for r in rows if r[5]), sum(1 for r in rows if r[1])), flush=True)
    print('fetch finished; passages are in the scratch file, to be read once')
else:
    res = json.load(open(SAMPLE)); lab = {}
    for l in open(LAB):
        if l.strip() and not l.startswith('#'): p = l.split(); lab[p[0]] = p[1:]
    D = {}
    for ym in MONTHS:
        rows = res[ym]['rows']; miss = [r[0] for r in rows if r[5] and r[0] not in lab]; assert not miss, miss
        d = [r for r in rows if lab.get(r[0], ['-'])[0] == 'D']; D[ym] = len(d)
        print('%s-%s: %2d D of %d drawn (%.0f percent) | flagged by the net %d | method or subject only %d | wording alone %d | text read for %d' % (
            ym[:4], ym[4:], len(d), len(rows), 100.0 * len(d) / len(rows), sum(1 for r in rows if r[5]), sum(1 for r in rows if lab.get(r[0], ['-'])[0] == 'M'),
            sum(1 for r in d if lab[r[0]][1:] == ['W']), sum(1 for r in rows if r[3] > 2000)))
    first = next((ym for ym in MONTHS if D[ym] >= 6), None)
    print('T1 first month with at least 6 of 30 is June to September: %s (first such month: %s)' % ('MET' if first in ('202606', '202607', '202608', '202609') else 'NOT MET', first))
    print('T2 April has at most 3: %s (%d)' % ('MET' if D['202604'] <= 3 else 'NOT MET', D['202604']))
    print('T3 August has at least 8: %s (%d)' % ('MET' if D['202608'] >= 8 else 'NOT MET', D['202608']))
    print('T4 November has at least 9: %s (%d)' % ('MET' if D['202611'] >= 9 else 'NOT MET', D['202611']))
    a = sum(D[m] for m in MONTHS[:5]); b = sum(D[m] for m in MONTHS[6:])
    print('T5 July to November hold at least three times January to May: %s (%d against %d)' % ('MET' if b >= 3 * a and b > 0 else 'NOT MET', b, a))
    print('SINK (November under 5 of 30): %s' % ('SINKS' if D['202611'] < 5 else 'does not sink'))
