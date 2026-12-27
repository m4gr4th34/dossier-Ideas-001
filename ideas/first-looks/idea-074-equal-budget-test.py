"""Idea 74 first look: when a 2026 paper about AI research agents claims a gain, does its abstract name a control given the same budget?

Written BEFORE any result was seen. One run. Everything printed is reported.

Data: the arXiv API (export.arxiv.org), abstracts only. Query: abstracts containing any of "AI scientist", "research agent",
"research agents", "autonomous research", "automated scientific discovery", "autonomous scientific discovery". Kept: first
versions published in 2026. This is a count of words in abstracts, not a reading of the papers: a paper can run a matched
control and not say so in its abstract.

Definitions (regular expressions, case-insensitive, fixed before the run):
  GAIN    = the abstract claims its system does better: outperform, surpass, exceed, improv, state-of-the-art, beats,
            higher than, gains over
  MATCHED = the abstract names a control or comparison at equal budget: same/equal/matched/fixed/identical followed within
            three words by budget, compute, cost, steps, tokens, calls, or iterations; or budget-matched, cost-matched,
            compute-matched, iso-cost, iso-compute, "equal steps", "at equal cost"
  COST    = the abstract mentions cost or budget at all: cost, budget, token usage/consumption, dollar sign, cheaper,
            compute budget, API calls

Predictions and pass marks:
  P1  At least 50 percent of the abstracts claim a gain (GAIN).
  P2  Among abstracts that claim a gain, at most 10 percent name a matched control (MATCHED).
  P3  Fewer than 40 percent of all abstracts mention cost or budget at all (COST).
  P4  The share naming a matched control is higher among abstracts published July to December than January to June.
"""
import re, time, urllib.request, urllib.parse, xml.etree.ElementTree as ET
print(__doc__)
Q = ' OR '.join('abs:"%s"' % t for t in ["AI scientist", "research agent", "research agents", "autonomous research", "automated scientific discovery", "autonomous scientific discovery"])
NS = {'a': 'http://www.w3.org/2005/Atom'}
rows, start = [], 0
while start < 3000:
    url = 'https://export.arxiv.org/api/query?' + urllib.parse.urlencode({'search_query': Q, 'sortBy': 'submittedDate', 'sortOrder': 'descending', 'start': start, 'max_results': 200})
    for attempt in range(4):
        try:
            feed = ET.fromstring(urllib.request.urlopen(url, timeout=60).read()); break
        except Exception as e:
            time.sleep(6)
    ents = feed.findall('a:entry', NS)
    if not ents: break
    for e in ents: rows.append((e.find('a:published', NS).text, ' '.join(e.find('a:summary', NS).text.split())))
    if rows[-1][0] < '2026': break
    start += 200; time.sleep(3.2)
r26 = [(p, s) for p, s in rows if p.startswith('2026')]
print('fetched %d abstracts; first versions published in 2026: %d (from %s to %s)' % (len(rows), len(r26), min(p for p, _ in r26)[:10], max(p for p, _ in r26)[:10]))
GAIN = re.compile(r'outperform|surpass|exceed|improv|state[- ]of[- ]the[- ]art|\bbeats?\b|higher than|gains? over', re.I)
MATCHED = re.compile(r'\b(same|equal|matched|fixed|identical)\b(\W+\w+){0,3}?\W+(budgets?|compute|costs?|steps|tokens?|calls|iterations)\b|budget-matched|cost-matched|compute-matched|iso-cost|iso-compute|equal steps|at equal cost', re.I)
COST = re.compile(r'\bcosts?\b|budget|token (usage|consumption)|\$\s?\d|cheaper|api calls', re.I)
n = len(r26); g = [(p, s) for p, s in r26 if GAIN.search(s)]; gm = [(p, s) for p, s in g if MATCHED.search(s)]; m_all = [1 for p, s in r26 if MATCHED.search(s)]; c = [1 for p, s in r26 if COST.search(s)]
h1 = [s for p, s in r26 if p[5:7] <= '06']; h2 = [s for p, s in r26 if p[5:7] >= '07']; m1 = sum(1 for s in h1 if MATCHED.search(s)); m2 = sum(1 for s in h2 if MATCHED.search(s))
pc = lambda a, b: 100.0 * a / b if b else float('nan')
print('abstracts claiming a gain: %d of %d = %.1f percent' % (len(g), n, pc(len(g), n)))
print('of those, naming a matched control: %d of %d = %.1f percent' % (len(gm), len(g), pc(len(gm), len(g))))
print('all abstracts naming a matched control: %d of %d = %.1f percent' % (len(m_all), n, pc(len(m_all), n)))
print('all abstracts mentioning cost or budget: %d of %d = %.1f percent' % (len(c), n, pc(len(c), n)))
print('matched control, January to June: %d of %d = %.1f percent; July to December: %d of %d = %.1f percent' % (m1, len(h1), pc(m1, len(h1)), m2, len(h2), pc(m2, len(h2))))
print('matched phrases found (phrase only, first 12):'); seen = []
for p, s in r26:
    mm = MATCHED.search(s)
    if mm and len(seen) < 12: seen.append(mm.group(0)); print('   "%s"' % mm.group(0))
print()
print('P1 at least 50 percent claim a gain:            %s' % ('MET' if pc(len(g), n) >= 50 else 'NOT MET'))
print('P2 at most 10 percent of gain claims matched:   %s' % ('MET' if pc(len(gm), len(g)) <= 10 else 'NOT MET'))
print('P3 fewer than 40 percent mention cost at all:   %s' % ('MET' if pc(len(c), n) < 40 else 'NOT MET'))
print('P4 matched share higher in July to December:    %s' % ('MET' if pc(m2, len(h2)) > pc(m1, len(h1)) else 'NOT MET'))
