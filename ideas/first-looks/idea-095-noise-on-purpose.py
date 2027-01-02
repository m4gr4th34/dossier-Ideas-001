"""Idea 95, first look (1 Jan 2027). ONE RUN.
Question: idea 93 let a blind search loose on cipher protocols with a key-rate calculation as the only referee, and the
search could only turn measurement directions. A search finds only what its knobs can reach. So give it one knob that
looks like pure waste: before error correction, the sender flips each of her own key bits at random with probability q.
Does an honest referee ever pay for that? Two papers of 2005 say it should (see below). This run asks whether a referee
written from first principles here, in forty lines, pays for it too, and where.

THE REFEREE (no solver, no library beyond numpy). The textbook setting: two parties share noisy entangled pairs; the
eavesdropper holds everything else; key from the Z measurement; one-way error correction. After the usual symmetrisation
the pair is a mix of four Bell states with weights p_I, p_Z, p_X, p_Y. Key-bit error rate: p_X + p_Y. The rate is
    r = S(X'|E) - H(X'|Y),   X' = the sender's bit after her own flips with probability q,
and for this state it has a closed form (worked out in the comments below): with c = 1 - 2q,
    S(X'|E) = 2 [ eta(l1+) + eta(l1-) + eta(l2+) + eta(l2-) ] - H(p),   eta(x) = -x log2 x,
    l1+- = (1/2) [ (p_I + p_Z)/2 +- sqrt( ((p_I - p_Z)/2)^2 + c^2 p_I p_Z ) ],  l2+- the same with p_X, p_Y,
    H(X'|Y) = h( q (1 - Q) + (1 - q) Q ).
  BB84 (two bases): the tests fix p_X + p_Y = Q and p_Z + p_Y = Q and leave p_Y free between 0 and Q; the eavesdropper
      gets the p_Y that makes r smallest.
  Six-state (three bases): p_X = p_Y = p_Z = Q / 2, nothing free.
  The sender gets the q between 0 and 0.5 that makes r largest. THRESHOLD = the error rate Q at which the best r reaches 0.

WHAT I KNEW BEFORE WRITING THE GUESSES (so the reader can discount them): the abstracts of the two 2005 papers, read
today, say only that added noise makes these protocols more robust; they give no figures. From memory of their bodies,
NOT read here: the tolerable error rate is said to rise from 11.0 to 12.4 percent for BB84 and from 12.6 or 12.7 to 14.1
for the six-state protocol. The pass marks below use those remembered figures. Nothing was computed before this header
was fixed; the closed form was derived on paper and checked only at q = 0 and q = 0.5 by hand.

GUESSES AND PASS MARKS (probability that the pass mark is met):
 P1 (0.90) With the knob at zero, the BB84 rate equals 1 - 2 h(Q) to within 0.000001 at Q = 2, 5, 8 and 11 percent.
 P2 (0.80) Thresholds with the knob at zero: BB84 between 10.95 and 11.05 percent, six-state between 12.55 and 12.70.
 P3 (0.70) With the knob free, the BB84 threshold lies between 12.3 and 12.5 percent.
 P4 (0.65) With the knob free, the six-state threshold lies between 14.0 and 14.2 percent.
 P5 (0.50) At 5 percent errors the best knob setting for BB84 is zero: noise on purpose does not pay at low error.
 P6 (0.70) At 12.3 percent errors the best knob setting for BB84 is above 0.3: close to the end, the sender spoils
           nearly a third of her own bits or more.
Expected met: 4.25 of 6.
WHAT WOULD SINK THE IDEA: with the knob free the BB84 threshold stays at or below 11.1 percent. Then this referee never
pays for the knob, and either the referee or the idea is wrong.
THE DRAFTER'S OWN BET: P5 will be met; the knob is worthless until the error rate is high.
"""
import numpy as np

def eta(x):
    x = np.clip(x, 0.0, None); return np.where(x > 0, -x * np.log2(np.where(x > 0, x, 1.0)), 0.0)
def h(x): return eta(x) + eta(1 - x)

# Where the closed form comes from. Write the three-party state as  sum_k sqrt(p_k) |Bell_k>|k>.  If the sender reads 0,
# the eavesdropper holds (unnormalised)  |v00><v00| + |v01><v01|  with  v00 = (sqrt(p_I)|I> + sqrt(p_Z)|Z>)/sqrt(2),
# v01 = (sqrt(p_X)|X> + sqrt(p_Y)|Y>)/sqrt(2); if she reads 1, the same with minus signs. Mixing the two with weights
# 1-q and q multiplies the off-diagonal terms by c = 1 - 2q and leaves two 2x2 blocks, whose eigenvalues are l1+- and l2+-.
def block(a2, b2, c):
    m = (a2 + b2) / 2.0; d = np.sqrt(np.clip(((a2 - b2) / 2.0) ** 2 + c * c * a2 * b2, 0.0, None)); return 0.5 * (m + d), 0.5 * (m - d)
def rate(pI, pZ, pX, pY, q):
    c = 1.0 - 2.0 * q; a, b = block(pI, pZ, c); e, f = block(pX, pY, c); Q = pX + pY
    HE = eta(pI) + eta(pZ) + eta(pX) + eta(pY)
    return 2.0 * (eta(a) + eta(b) + eta(e) + eta(f)) - HE - h(q * (1 - Q) + (1 - q) * Q)

QS = np.linspace(0.0, 0.5, 1001)[:-1]                               # the knob: 0, 0.0005, ..., 0.4995
def bb84(Q, qs=QS, nt=4001):
    t = np.linspace(0.0, Q, nt)[None, :]; q = np.asarray(qs, float)[:, None]
    return rate(1 - 2 * Q + t, Q - t, Q - t, t, q).min(axis=1)       # the eavesdropper's choice of p_Y, for every knob setting
def six(Q, qs=QS):
    q = np.asarray(qs, float); return rate(1 - 1.5 * Q, Q / 2, Q / 2, Q / 2, q)
def best(f, Q):
    r = f(Q); k = int(np.argmax(r)); return float(r[k]), float(QS[k])
def threshold(f, knob_free, lo=0.02, hi=0.20):
    g = (lambda Q: best(f, Q)[0]) if knob_free else (lambda Q: float(f(Q, qs=[0.0])[0]))
    for _ in range(60):
        mid = 0.5 * (lo + hi); lo, hi = (mid, hi) if g(mid) > 1e-9 else (lo, mid)
    return 0.5 * (lo + hi)

print('knob at zero, BB84 rate against 1 - 2 h(Q):')
dmax = 0.0
for Q in (0.02, 0.05, 0.08, 0.11):
    r0 = float(bb84(Q, qs=[0.0])[0]); ref = float(1 - 2 * h(np.array(Q))); dmax = max(dmax, abs(r0 - ref)); print('  Q = %4.1f percent: %.8f  against  %.8f' % (100 * Q, r0, ref))
tb0, ts0 = threshold(bb84, False), threshold(six, False); tb1, ts1 = threshold(bb84, True), threshold(six, True)
print('thresholds, knob at zero: BB84 %.3f percent, six-state %.3f percent' % (100 * tb0, 100 * ts0))
print('thresholds, knob free:    BB84 %.3f percent, six-state %.3f percent' % (100 * tb1, 100 * ts1))
print('best knob setting and rate, BB84 (rate with the knob at zero in brackets):')
tab = {}
for Q in (0.01, 0.03, 0.05, 0.07, 0.09, 0.10, 0.105, 0.11, 0.115, 0.12, 0.123):
    r, q = best(bb84, Q); r0 = float(bb84(Q, qs=[0.0])[0]); tab[Q] = (r, q, r0); print('  Q = %5.2f percent: best q = %.4f, rate %.6f  (%.6f)' % (100 * Q, q, r, r0))
first = next((Q for Q in np.arange(0.001, 0.125, 0.001) if best(bb84, float(Q))[1] > 0), None)
print('lowest error rate, in steps of 0.1 percent, at which the best knob setting is above zero (BB84):', 'none' if first is None else '%.1f percent' % (100 * first))
print('best knob setting and rate, six-state:')
for Q in (0.05, 0.10, 0.125, 0.13, 0.14):
    r, q = best(six, Q); print('  Q = %5.2f percent: best q = %.4f, rate %.6f  (%.6f)' % (100 * Q, q, r, float(six(Q, qs=[0.0])[0])))
P = [dmax < 1e-6, 0.1095 <= tb0 <= 0.1105 and 0.1255 <= ts0 <= 0.1270, 0.123 <= tb1 <= 0.125, 0.140 <= ts1 <= 0.142, tab[0.05][1] == 0.0, tab[0.123][1] > 0.3]
print('P1..P6 met:', P, '=', sum(P), 'of 6; expected 4.25')
print('SINK MARK (BB84 threshold with the knob free at or below 11.1 percent):', 'REACHED' if tb1 <= 0.111 else 'not reached')
