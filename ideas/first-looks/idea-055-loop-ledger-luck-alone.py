"""Idea 55, fourth look: what does luck alone write into the ledger? An idealised sequential test, simulated.

Written on 29 December 2026 BEFORE this was run. This is NOT the engine's exact rule (its framework uses a generalised
test on pairs of games, with bounds that changed over the years). It is the textbook version of the same kind of test:
results arrive one at a time with noise; the test compares "worth nothing" with "worth the full amount d" and stops as
soon as the evidence for one is 19 times the evidence for the other (the usual 5 percent error rates). The recorded gain
of a change is its average result when the test stops.

The question: when a change that is truly worth NOTHING passes by luck, what gain is written down for it? The drafter's
belief before the run, from the symmetry of such tests: about the same as for a change truly worth the full amount.

Simulation: 20,000 tests of a change worth nothing and 20,000 of a change worth d, with d = 0.05 standard deviations per
result, seed 55. One run. Everything printed is reported.

Predictions, each with the drafter's probability, and pass marks:
  Z1 (85 percent)  Among tests that pass, the mean recorded gain of changes worth nothing is within 10 percent of the
                   mean recorded gain of changes worth the full amount d.
  Z2 (80 percent)  Both of those means are above d: every passing change is written down as worth more than the full
                   amount the test was looking for.
  Z3 (75 percent)  Between 3 and 7 percent of the changes worth nothing pass.
"""
import numpy as np
print(__doc__)
rng = np.random.default_rng(55); d = 0.05; A = np.log(19.0); out = {}
for name, mu in (('worth nothing', 0.0), ('worth half of d', d / 2), ('worth the full amount d', d)):
    N = 20000; s = np.zeros(N); n = np.zeros(N); alive = np.ones(N, bool); passed = np.zeros(N, bool)
    while alive.any():
        k = int(alive.sum()); x = rng.normal(mu, 1.0, (k, 200)); cs = s[alive][:, None] + np.cumsum(x, axis=1); steps = n[alive][:, None] + np.arange(1, 201)[None, :]; llr = d * cs - d * d / 2 * steps
        hit = np.abs(llr) >= A; first = np.where(hit.any(axis=1), hit.argmax(axis=1), -1); idx = np.where(alive)[0]
        for j, f in zip(idx[first >= 0], first[first >= 0]): pass
        done = first >= 0; rows = np.arange(k)
        s[idx] = np.where(done, cs[rows, np.maximum(first, 0)], cs[:, -1]); n[idx] = np.where(done, steps[rows, np.maximum(first, 0)], steps[:, -1]); passed[idx[done]] = llr[rows[done], first[done]] > 0; alive[idx[done]] = False
    est = s / n; out[name] = (passed.mean(), est[passed].mean(), n[passed].mean())
    print('%-24s passed %.1f percent of %d tests; mean recorded gain of those that passed %.4f (%.2f times d); mean results before stopping %.0f' % (name, 100 * passed.mean(), N, est[passed].mean(), est[passed].mean() / d, n[passed].mean()))
a, b = out['worth nothing'], out['worth the full amount d']
print('recorded gain of a passing change worth nothing, over that of a passing change worth d: %.3f' % (a[1] / b[1]))
print('Z1 within 10 percent of each other: %s' % ('MET' if abs(a[1] / b[1] - 1) <= 0.10 else 'NOT MET'))
print('Z2 both means above d: %s' % ('MET' if a[1] > d and b[1] > d else 'NOT MET'))
print('Z3 between 3 and 7 percent of the changes worth nothing pass: %s' % ('MET' if 0.03 <= a[0] <= 0.07 else 'NOT MET'))
print('done')
