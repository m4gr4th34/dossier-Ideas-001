"""Idea 79 fourth look: do the stated probabilities beat a rule that needs no judgment, the running hit rate?

Written on 29 December 2026 AFTER the second and third looks and BEFORE this score was computed. The second look compared
the stated probabilities with two fixed numbers: 56.4 percent (known beforehand, but stale) and the group's own hit rate
(known only in hindsight). The fair rival is in between: before each look, say for every prediction the share of all
earlier printed verdicts that were MET. The drafter's rough guess, made in its head before writing this, was that the
two scores would be about equal, near 0.20. One run. Everything printed is reported.

Order of the looks that carry probabilities, as they were run (28 and 29 December): idea 78 second look, by month,
length, distinct; idea 80; idea 81 first, second and third looks. Verdicts counted as earlier: every verdict printed by
ideas below 78, by idea 78's first look and by idea 79's first look, then each look above as it finishes.

Predictions, each with the drafter's probability, and pass marks:
  R1 (50 percent)  The running hit rate has a lower (better) Brier score than the stated probabilities.
  R2 (65 percent)  The two Brier scores differ by less than 0.010.
"""
import glob, re, os
print(__doc__)
tok = re.compile(r'NOT MET|MET'); order = ['idea-078-solo-author-second-look', 'idea-078-solo-author-by-month', 'idea-078-solo-author-length', 'idea-078-solo-author-distinct', 'idea-080-longer-papers', 'idea-081-abstract-ceiling', 'idea-081-abstract-ceiling-second-look', 'idea-081-abstract-ceiling-third-look']
hit = tot = 0
for f in sorted(glob.glob('ideas/first-looks/idea-*.out.txt')):
    b = os.path.basename(f)[:-8]; n = int(re.search(r'idea-(\d+)', b).group(1))
    if 'first-run-with-error' in b or b in order or n > 79 or (n == 79 and b != 'idea-079-own-scorecard'): continue
    v = tok.findall(open(f).read()); hit += sum(x == 'MET' for x in v); tot += len(v)
print('earlier verdicts before the first of these looks: %d of %d MET, %.1f percent' % (hit, tot, 100.0 * hit / tot))
bs = br = 0.0; k = 0
for b in order:
    s = 'ideas/first-looks/' + b + '.py'; lab = dict((m.group(1), int(m.group(2)) / 100.0) for m in re.finditer(r'^\s+([A-Z]\d)\s+\((\d+) percent\)', open(s).read(), re.M)); run = hit / tot; got = []
    for line in open(s[:-3] + '.out.txt'):
        m = re.match(r'([A-Z]\d) .*?(NOT MET|MET)\s*$', line.strip())
        if m and m.group(1) in lab: got.append((lab[m.group(1)], m.group(2) == 'MET'))
    for p, h in got: bs += (p - h) ** 2; br += (run - h) ** 2; k += 1
    print('%-42s running hit rate said %.1f percent; predictions %d, met %d' % (b, 100 * run, len(got), sum(h for p, h in got)))
    hit += sum(h for p, h in got); tot += len(got)
bs /= k; br /= k
print('predictions scored: %d. Brier score: stated probabilities %.3f; running hit rate %.3f; difference (stated minus running) %+.3f' % (k, bs, br, bs - br))
print('R1 running hit rate scores better than the stated probabilities: %s' % ('MET' if br < bs else 'NOT MET'))
print('R2 the two scores differ by less than 0.010: %s' % ('MET' if abs(bs - br) < 0.010 else 'NOT MET'))
print('done')
