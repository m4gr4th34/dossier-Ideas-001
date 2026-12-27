# Idea 75 follow-up, NOT blind (run after the first result was seen): the first run read only the first code listed in each row.
# Here every [n,k,d] group in a row is read and the largest distance kept. Same line fit as before. No names printed.
import csv, re, sys
rows = list(csv.DictReader(open(sys.argv[1] if len(sys.argv) > 1 else 'data/qec_exp.csv', encoding='utf-8')))
multi = 0; ex = []
for r in rows:
    if not (r.get('Year') or '').strip().isdigit(): continue
    g = re.findall(r'\[+\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)\s*\]+', r['Code Parameters'] or ''); multi += len(g) > 1
    ex.append((int(r['Year']), max([int(x[2]) for x in g]) if g else None, r['Code Name'], r['Platform']))
print('rows listing more than one code: %d of %d' % (multi, len(ex)))
rec = lambda y: max([e[1] for e in ex if e[0] <= y and e[1]] or [0])
print('distance record by year (largest distance in any row):', ', '.join('%d: %d' % (y, rec(y)) for y in range(2011, 2027)))
yrs = list(range(2011, 2024)); ys = [rec(y) for y in yrs]; n = len(yrs); mx = sum(yrs) / n; my = sum(ys) / n
b = sum((x - mx) * (y - my) for x, y in zip(yrs, ys)) / sum((x - mx) ** 2 for x in yrs); a = my - b * mx
print('line 2011 to 2023: +%.2f per year; forecast for 2026 = %.1f; actual 2026 record = %d; difference = %.1f' % (b, a + b * 2026, rec(2026), rec(2026) - (a + b * 2026)))
top = sorted([e for e in ex if e[1]], key=lambda e: -e[1])[:6]
print('largest distances listed (year, distance, code, platform):'); [print('   %d  d=%d  %s  %s' % e) for e in top]
