"""Idea 77 first look: how fast are language models entering quantum physics papers?

Written BEFORE any count was seen (the query form was tested once on an unrelated category, number theory, for January 2025).
One run. Everything printed is reported.

Data: the arXiv API (export.arxiv.org), counts only. For each month from January 2025 to December 2026 (December 2026 runs to
the 27th), two counts of papers in the category quant-ph by date of first submission: all of them, and those whose abstract
contains any of: "language model", "language models", LLM, LLMs, "AI agent", "AI agents", "AI-assisted", "AI scientist".
The share is the second count over the first. It counts words in abstracts: a paper can use such tools and not say so, and a
paper can mention them without using them.

Predictions and pass marks:
  P1  The share in December 2026 is at least twice the share in December 2025.
  P2  The share in December 2026 is at least 2.0 percent.
  P3  The share rises from each half-year to the next: first half 2025, second half 2025, first half 2026, second half 2026.
  P4  At least 600 quant-ph abstracts in 2026 contain one of the phrases.
"""
import re, time, calendar, urllib.request, urllib.parse
print(__doc__)
TERMS = '(abs:"language model" OR abs:"language models" OR abs:LLM OR abs:LLMs OR abs:"AI agent" OR abs:"AI agents" OR abs:"AI-assisted" OR abs:"AI scientist")'
def count(q):
    url = 'https://export.arxiv.org/api/query?' + urllib.parse.urlencode({'search_query': q, 'max_results': 1})
    for attempt in range(5):
        try:
            m = re.search(r'<opensearch:totalResults[^>]*>(\d+)<', urllib.request.urlopen(url, timeout=60).read().decode()); 
            if m: return int(m.group(1))
        except Exception as e: pass
        time.sleep(8)
    raise SystemExit('no count for ' + q)
rows = []
for y in (2025, 2026):
    for mth in range(1, 13):
        last = 27 if (y, mth) == (2026, 12) else calendar.monthrange(y, mth)[1]; rng = 'submittedDate:[%d%02d010000 TO %d%02d%02d2359]' % (y, mth, y, mth, last)
        a = count('cat:quant-ph AND ' + rng); time.sleep(3.2); b = count('cat:quant-ph AND ' + rng + ' AND ' + TERMS); time.sleep(3.2)
        rows.append((y, mth, a, b)); print('%d-%02d  all %5d  with a phrase %4d  share %.2f percent' % (y, mth, a, b, 100.0 * b / a if a else float('nan')), flush=True)
sh = lambda rs: 100.0 * sum(r[3] for r in rs) / max(1, sum(r[2] for r in rs))
h = [sh([r for r in rows if r[0] == y and (r[1] <= 6) == first]) for y, first in ((2025, True), (2025, False), (2026, True), (2026, False))]
d25 = sh([r for r in rows if r[:2] == (2025, 12)]); d26 = sh([r for r in rows if r[:2] == (2026, 12)]); tot26 = sum(r[3] for r in rows if r[0] == 2026); tot25 = sum(r[3] for r in rows if r[0] == 2025)
print('share by half-year: %.2f, %.2f, %.2f, %.2f percent' % tuple(h))
print('December 2025: %.2f percent; December 2026 (to the 27th): %.2f percent; ratio %.2f' % (d25, d26, d26 / d25 if d25 else float('inf')))
print('abstracts with a phrase: %d in 2025, %d in 2026; all quant-ph: %d in 2025, %d in 2026' % (tot25, tot26, sum(r[2] for r in rows if r[0] == 2025), sum(r[2] for r in rows if r[0] == 2026)))
print()
print('P1 December share at least doubled:        %s' % ('MET' if d25 and d26 / d25 >= 2 else 'NOT MET'))
print('P2 December 2026 share at least 2 percent: %s' % ('MET' if d26 >= 2.0 else 'NOT MET'))
print('P3 share rises every half-year:            %s' % ('MET' if h[0] < h[1] < h[2] < h[3] else 'NOT MET'))
print('P4 at least 600 such abstracts in 2026:    %s' % ('MET' if tot26 >= 600 else 'NOT MET'))
