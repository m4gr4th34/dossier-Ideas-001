# Epic result of 28 Dec 2026 (remake, 29 Dec 2026 about 20:42 PT): checks on the paper's own numbers.
# Source read: arXiv:2607.12002v1 (the preprint of Science, doi 10.1126/science.aej9605), main text and appendices B, F, H.
# ONE check here could sink the headline, and its pass mark is written before the run:
#   SINK TEST. The paper gives the fidelity as 0.730(11) from 303, 259 and 260 heralded events in the XX, YY and ZZ bases.
#   I recompute the standard error from those counts alone (binomial, correlators taken as equal). If the fidelity is then
#   within 3 of MY standard errors of 0.5 (the line between entangled and not), the claim is shaky.
#   My probability that it sinks: 3 percent. My probability that my standard error is within a factor 1.5 of theirs: 35 percent
#   (a rough estimate in my head beforehand already suggested mine would be larger, so this is not a blind guess).
# The rest is arithmetic on printed numbers, no prediction: success per attempt, pairs per hour, hours needed, and the
# ratio to the best rate the cavity route has reported (up to 1 Hz, Knaut et al., Nature 629, 573, 2024, as read in its text).
import math
pA, pB = 0.0023, 0.0030; p = pA * pB / 2; rate = 1000.0
n = (303, 259, 260); F = 0.730; c = (1 - 4 * F) / 3
se_c = [math.sqrt((1 - c * c) / k) for k in n]; se_F = math.sqrt(sum(s * s for s in se_c)) / 4
print('success per attempt: %.2f in a million' % (p * 1e6))
print('at %d attempts a second: one pair every %.1f minutes at best, %.1f pairs an hour' % (rate, 1 / (p * rate) / 60, p * rate * 3600))
print('the %d measured pairs need at least %.0f hours of attempts' % (sum(n), sum(n) / (p * rate) / 3600))
print('mean correlator implied by F = 0.730: %.2f' % c)
print('my standard error on F from the counts: %.3f (paper: 0.011); ratio %.2f' % (se_F, se_F / 0.011))
print('F above 0.5 by %.1f of my standard errors (by %.1f of theirs)' % ((F - 0.5) / se_F, (F - 0.5) / 0.011))
print('SINK TEST: %s' % ('SINKS' if (F - 0.5) / se_F < 3 else 'does not sink'))
print('cavity route, best reported rate 1 a second: %.0f times faster than this link' % (1.0 / (p * rate)))
print('waveguides that passed the structural check: 99 percent of 8,336; emitters characterised: 90 in 52 waveguides; candidate pairs found: 4')
