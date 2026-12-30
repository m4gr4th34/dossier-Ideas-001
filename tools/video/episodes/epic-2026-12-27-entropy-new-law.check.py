# Epic result of 27 Dec 2026 (remake, 30 Dec): "a law for quantum entropy beyond strong subadditivity".
# A check that could sink the telling. Written 30 Dec 2026, 13:35 PT, BEFORE its one run.
#
# What the two sources say (read through indexes and READMEs, not the papers' full text):
#   - Anthropic crypto-notes, note 000220 (22 Dec 2026, signed "By Claude"): an inequality on 28 systems that is the
#     classical Zhang-Yeung inequality on four of them plus a penalty for how far the other 24 are from copies of those
#     four; it says the inequality does not follow from strong subadditivity (SSA) and weak monotonicity (WMO).
#   - Berta, Fanizza and Fraser (mid-December 2026): a stronger inequality on five systems.
# What this script CAN test, on four systems, with nothing taken on trust:
#   Zhang-Yeung:  ZY = I(A;B) + I(A;CD) + 3 I(C;D|A) + I(C;D|B) - 2 I(C;D)  >= 0  (a theorem for classical variables, 1998)
#
# PREDICTIONS, with my probability and the pass mark, fixed before the run:
#   P1 (0.97)  The classical basic laws alone do NOT imply ZY: a linear program over the four-variable Shannon cone finds
#              ZY < -1e-6.  (Known since 1998. If this fails, my formula or my program is wrong.)
#   P2 (0.93)  The quantum basic laws (SSA and WMO, four systems plus a purifier) do NOT imply ZY: the linear program finds
#              ZY < -1e-6.  SINK MARK: if the minimum is >= 0, the old law already contains ZY on four systems, the "new law"
#              has no room to live in at its four-system core, and the video is not made as planned.
#   P3 (0.99)  ZY >= -1e-9 on every one of 20,000 random classical distributions of four variables. (A theorem; tests the formula.)
#   P4 (0.90)  ZY >= -1e-9 on every one of 20,000 random four-part quantum states. (OPEN: nobody has proved plain ZY for
#              quantum states and no violation is known. A violation here would be news and would need checking twice.)
# One run, seed 1227. Reported whatever comes out.
import itertools, numpy as np
from scipy.optimize import linprog
rng = np.random.default_rng(1227)
P = 'ABCD'; SUB = [frozenset(c) for r in range(1, 5) for c in itertools.combinations(P, r)]; IDX = {s: i for i, s in enumerate(SUB)}
def vec(terms):                                    # linear form over the 15 entropies: {subset string: coefficient}
    v = np.zeros(15)
    for k, c in terms.items():
        if k: v[IDX[frozenset(k)]] += c
    return v
def I(X, Y, Z=''):                                 # I(X;Y|Z) = S(XZ) + S(YZ) - S(XYZ) - S(Z)
    u = lambda *a: ''.join(sorted(set(''.join(a))))
    return vec({u(X, Z): 1}) + vec({u(Y, Z): 1}) - vec({u(X, Y, Z): 1}) - vec({u(Z): 1})
ZY = I('A', 'B') + I('A', 'CD') + 3 * I('C', 'D', 'A') + I('C', 'D', 'B') - 2 * I('C', 'D')

def shannon_rows():                                # monotonicity and submodularity (elemental forms), as  row . h >= 0
    rows = []; full = frozenset(P)
    for x in P: rows.append(vec({''.join(sorted(full)): 1}) - vec({''.join(sorted(full - {x})): 1}))
    for x, y in itertools.combinations(P, 2):
        rest = [p for p in P if p not in (x, y)]
        for r in range(len(rest) + 1):
            for K in itertools.combinations(rest, r): rows.append(I(x, y, ''.join(K)))
    return np.array(rows)
def quantum_rows():                                # every SSA instance on five parties ABCDE with ABCDE pure; S(X with E) = S(complement)
    five = 'ABCDE'; rows = []
    def S(sub):
        sub = frozenset(sub)
        if 'E' in sub: sub = frozenset(five) - sub
        v = np.zeros(15)
        if sub: v[IDX[sub]] = 1
        return v
    for r1 in range(1, 5):
        for X in itertools.combinations(five, r1):
            rest1 = [p for p in five if p not in X]
            for r2 in range(1, len(rest1) + 1):
                for Y in itertools.combinations(rest1, r2):
                    if X > Y: continue
                    rest2 = [p for p in rest1 if p not in Y]
                    for r3 in range(len(rest2) + 1):
                        for Z in itertools.combinations(rest2, r3):
                            rows.append(S(X + Z) + S(Y + Z) - S(X + Y + Z) - S(Z))
    return np.unique(np.round(np.array(rows), 9), axis=0)
def lp(rows, name):
    norm = vec({'A': 1, 'B': 1, 'C': 1, 'D': 1})  # scale: the four single entropies sum to 1
    r = linprog(ZY, A_ub=-rows, b_ub=np.zeros(len(rows)), A_eq=[norm], b_eq=[1], bounds=[(0, None)] * 15, method='highs')
    print('%s: %d inequalities; least value of ZY when the four single entropies sum to 1: %.6f' % (name, len(rows), r.fun))
    print('   the point: ' + ', '.join('%s=%.3f' % (''.join(sorted(s)), r.x[i]) for i, s in enumerate(SUB)))
    return r.fun
def H(p):
    p = p[p > 1e-15]; return float(-(p * np.log2(p)).sum())
def classical(n):
    worst = 9.0
    for t in range(n):
        d = rng.integers(2, 4, size=4); k = int(np.prod(d))
        if t % 3 == 0: p = rng.dirichlet(np.ones(k))
        elif t % 3 == 1: p = rng.dirichlet(np.ones(k) * 0.15)
        else:
            p = np.zeros(k); m = rng.integers(2, min(k, 8) + 1); p[rng.choice(k, m, replace=False)] = rng.dirichlet(np.ones(m))
        p = p.reshape(d); h = np.zeros(15)
        for s, i in IDX.items():
            ax = tuple(j for j, x in enumerate(P) if x not in s); h[i] = H(p.sum(axis=ax).ravel())
        worst = min(worst, float(ZY @ h))
    return worst
def quantum(n):
    worst = 9.0; kinds = {}
    for t in range(n):
        d = [2, 2, 2, 2] if t % 4 else list(rng.integers(2, 4, size=4)); k = int(np.prod(d)); e = int(rng.choice([1, 2, 3, 4, 8, k]))
        kind = t % 3
        if kind == 0: psi = rng.normal(size=(k, e)) + 1j * rng.normal(size=(k, e))                 # Haar-like
        elif kind == 1:                                                                               # few amplitudes
            psi = np.zeros((k, e), complex); m = int(rng.integers(2, 7)); ii = rng.choice(k * e, m, replace=False)
            psi.ravel()[ii] = rng.normal(size=m) + 1j * rng.normal(size=m)
        else:                                                                                         # equal weights, random phases, random support
            psi = np.zeros((k, e), complex); m = int(rng.integers(2, k * e + 1)); ii = rng.choice(k * e, m, replace=False)
            psi.ravel()[ii] = np.exp(2j * np.pi * rng.random(m))
        psi /= np.linalg.norm(psi); rho = (psi @ psi.conj().T).reshape(d + d); h = np.zeros(15)
        for s, i in IDX.items():
            keep = [j for j, x in enumerate(P) if x in s]; drop = [j for j in range(4) if j not in keep]
            r = rho
            for off, j in enumerate(sorted(drop, reverse=True)): r = np.trace(r, axis1=j, axis2=j + r.ndim // 2)
            dk = int(np.prod([d[j] for j in keep])); ev = np.linalg.eigvalsh(r.reshape(dk, dk)); h[i] = H(np.clip(ev.real, 0, 1))
        v = float(ZY @ h); kinds[kind] = min(kinds.get(kind, 9.0), v); worst = min(worst, v)
    return worst, kinds
m1 = lp(shannon_rows(), 'classical basic laws (Shannon)'); m2 = lp(quantum_rows(), 'quantum basic laws (SSA and WMO, with a purifier)')
c = classical(20000); q, kinds = quantum(20000)
print('least ZY over 20,000 random classical distributions: %.6f bits' % c)
print('least ZY over 20,000 random quantum states: %.6f bits  (by kind: dense %.4f, few amplitudes %.4f, equal weights %.4f)' % (q, kinds[0], kinds[1], kinds[2]))
print('P1 classical basic laws do not imply ZY: %s' % ('MET' if m1 < -1e-6 else 'NOT MET'))
print('P2 quantum basic laws do not imply ZY: %s%s' % ('MET' if m2 < -1e-6 else 'NOT MET', '' if m2 < -1e-6 else '  <-- SINK'))
print('P3 ZY holds on every random classical distribution: %s' % ('MET' if c >= -1e-9 else 'NOT MET'))
print('P4 ZY holds on every random quantum state: %s' % ('MET' if q >= -1e-9 else 'NOT MET'))
