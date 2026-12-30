# Side quest "Who gets better with age?" (30 Dec 2026, about 06:41 PT): a check on the headline "45% of older adults improved".
# Source read (through a reader, stored copy of 29 Dec): Levy and Slade, "Aging Redefined: Cognitive and Physical Improvement
# with Positive Age Beliefs", Geriatrics 11(2), 28 (2026), Health and Retirement Study. Its definitions: improved = last
# follow-up minus baseline above 0 on the 27-point telephone test of thinking (n = 11,314) or on a timed 2.5 m walk (n = 4,638);
# stricter = more than 1 point, or more than 5 cm/s. Reported: 31.88% and 28.00% improved (stricter 22.50% and 26.71%);
# the whole sample's mean change was -1.39 points and -11.69 cm/s.
# THE QUESTION: if NOBODY truly improved (every person's true change equal to the sample's mean decline) and the only spread
# were test-to-test noise, what share would still show a gain?
# ASSUMPTIONS, mine, not the paper's: a standard deviation between people of 4.3 points on the thinking test and 25 cm/s on the
# walk; a test-retest reliability of 0.7 as the central case, 0.5 to 0.9 as the range (published reliabilities for short walk
# tests in older adults run from about 0.4 to above 0.9; I found no figure for this telephone test and say so).
# SINK TEST, pass mark written before the run: if noise alone gives at least 25% "improved" on the thinking test at reliability
# 0.7, the 32% headline cannot be read as "a third truly got sharper". My probability that it sinks: 70% (a rough sum in my
# head beforehand gave about 28%, so this is not a blind guess). Second guess: on the walk, noise alone at 0.7 falls short of
# the stricter figure (26.71%) by at least 8 points, so some walking gains are real: 60%.
import numpy as np
rng = np.random.default_rng(20261230); N = 400000
def share(sd, rel, mean_change, strict, integer):
    e = sd * np.sqrt(1 - rel); d = mean_change + rng.normal(0, e, N) - rng.normal(0, e, N)
    if integer: d = np.rint(d)
    return 100 * np.mean(d > 0), 100 * np.mean(d > strict)
print('reliability | thinking test: any gain, gain over 1 point | walk: any gain, gain over 5 cm/s   (noise alone, nobody truly improving)')
for rel in (0.5, 0.6, 0.7, 0.8, 0.9):
    a, b = share(4.3, rel, -1.39, 1, True); c, d = share(25.0, rel, -11.69, 5, False)
    print('%.1f | %.1f%%, %.1f%% | %.1f%%, %.1f%%' % (rel, a, b, c, d))
a, b = share(4.3, 0.7, -1.39, 1, True); c, d = share(25.0, 0.7, -11.69, 5, False)
print('reported by the paper: thinking 31.88%, stricter 22.50%; walk 28.00%, stricter 26.71%')
print('SINK TEST (thinking, reliability 0.7): noise alone gives %.1f%% -> %s' % (a, 'SINKS the reading "a third truly got sharper"' if a >= 25 else 'does not sink'))
print('second guess (walk, stricter, reliability 0.7): noise alone %.1f%% against 26.71%% reported, short by %.1f points -> %s' % (d, 26.71 - d, 'met' if 26.71 - d >= 8 else 'not met'))
