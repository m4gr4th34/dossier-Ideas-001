# Idea 57 first test: are a quantum computer's errors independent across gate zones and across consecutive shots?
# Data: Quantinuum's public specification data (GitHub CQCL/quantinuum-hardware-specifications, commit 59e68bb): for each machine
# and date, two-qubit randomized benchmarking run in several gate zones at once, with the outcome of every shot in order.
# WRITTEN BEFORE THE RUN (19 Dec 2026, about 19:15 PT), after reading only the layout of one file. Run once.
# A failure is a zone whose two-qubit outcome differs from the expected one in that shot. The bit order is taken to be whichever
# of the two possible orders reproduces the maker's own stored survival counts; the match rate is printed.
# P1 (space): within a shot, failures in different zones go together. Statistic R = variance of the number of failed zones per
#     shot, summed over circuits, divided by what independence gives (the sum of the zones' own variances). Independence: R = 1.
#     Prediction: R above 1, above the 97.5th percentile of a shuffled null (shots permuted separately in each zone), and the
#     bootstrap interval over circuits excluding 1.
# P2 (time): within a circuit and zone, a failure makes a failure in the next shot more likely. Statistic: pooled lag-1
#     autocorrelation of failures minus its mean under shuffled shot order. Prediction: above zero and above the 97.5th
#     percentile of the shuffled null.
# The maker reports no significant correlated errors between zones in its own analyses; these predictions bet against that.
import json, glob, os, sys, re
import numpy as np
base = sys.argv[1]; rng = np.random.default_rng(1)
def load(path):
    d = json.load(open(path)); pairs = list(d['survival'].keys()); circ = []
    exp = {re.sub(r'[^0-9,]', '', k): v for k, v in d['expected_output'].items()}
    best = None
    for order in (0, 1):
        ok = tot = 0; out = []
        for k, v in d['raw_data'].items():
            key = re.sub(r'[^0-9,]', '', k); L, r = key.split(','); shots = v['c'] if isinstance(v, dict) else v; e = exp.get(key)
            if e is None or not shots: continue
            F = np.zeros((len(shots), len(pairs)), dtype=np.int8)
            for z, p in enumerate(pairs):
                q = [int(x) for x in p.split(',')]; want = e[p]
                for s, bits in enumerate(shots):
                    b = bits if order == 0 else bits[::-1]
                    F[s, z] = 0 if ''.join(b[i] for i in q) == want else 1
                try:
                    tot += 1; ok += int(d['survival'][p][L][r] == len(shots) - int(F[:, z].sum()))
                except Exception: pass
            out.append((int(L), F))
        if best is None or ok > best[0]: best = (ok, tot, out, order)
    return best
stats = []; allc = []
for path in sorted(glob.glob(base + '/data/*/*/TQ_RB*.json')):
    mach, date = path.split('/')[-3], path.split('/')[-2]
    try: ok, tot, out, order = load(path)
    except Exception as ex: print(mach, date, 'could not be read:', type(ex).__name__); continue
    fails = sum(int(F.sum()) for _, F in out); n = sum(F.size for _, F in out)
    print(f'{mach} {date}: circuits {len(out)}, zones {out[0][1].shape[1] if out else 0}, shots per circuit {out[0][1].shape[0] if out else 0}, stored survival counts reproduced {ok}/{tot}, failures {fails} of {n} zone-shots')
    if tot and ok / tot >= 0.99: allc += [(mach, date, L, F) for L, F in out]
print('circuits used (files whose stored counts are reproduced at 99% or better):', len(allc), '| zone-shots', sum(F.size for *_, F in allc), '| failures', sum(int(F.sum()) for *_, F in allc))
def space(circs):
    num = sum(F.sum(1).var(ddof=1) for F in circs); den = sum(F.var(0, ddof=1).sum() for F in circs); return num / den
def time1(circs):
    num = den = 0.0
    for F in circs:
        X = F - F.mean(0); num += (X[:-1] * X[1:]).sum(); den += (X * X).sum()
    return num / den
def report(circs, label):
    Fs = [F.astype(float) for F in circs if F.shape[0] > 2 and F.shape[1] > 1]
    R = space(Fs); nullR = []
    for _ in range(300): nullR.append(space([np.column_stack([rng.permutation(F[:, z]) for z in range(F.shape[1])]) for F in Fs]))
    bs = [space([Fs[i] for i in rng.integers(0, len(Fs), len(Fs))]) for _ in range(1000)]
    a = time1(Fs); nulla = [time1([F[rng.permutation(F.shape[0])] for F in Fs]) for _ in range(300)]
    bsa = [time1([Fs[i] for i in rng.integers(0, len(Fs), len(Fs))]) for _ in range(1000)]
    ex = a - np.mean(nulla)
    print(f'{label}: circuits {len(Fs)}')
    print(f'   space R = {R:.3f} (bootstrap 95% {np.percentile(bs,2.5):.3f} to {np.percentile(bs,97.5):.3f}); shuffled null mean {np.mean(nullR):.3f}, 97.5th percentile {np.percentile(nullR,97.5):.3f}')
    print(f'   time  excess lag-1 autocorrelation = {ex:+.4f} (bootstrap 95% {np.percentile(bsa,2.5)-np.mean(nulla):+.4f} to {np.percentile(bsa,97.5)-np.mean(nulla):+.4f}); shuffled null 97.5th percentile {np.percentile(nulla,97.5)-np.mean(nulla):+.4f}')
    return R, np.percentile(bs, 2.5), np.percentile(nullR, 97.5), ex, np.percentile(nulla, 97.5) - np.mean(nulla)
R, lo, n975, ex, a975 = report([F for *_, F in allc], 'ALL machines and dates')
print('P1 (space):', 'MET' if (R > 1 and R > n975 and lo > 1) else 'NOT MET'); print('P2 (time):', 'MET' if (ex > 0 and ex > a975) else 'NOT MET')
print('== by machine, for the record')
for m in sorted(set(c[0] for c in allc)): report([F for mm, _, _, F in allc if mm == m], m)
print('== by sequence length (two shortest against the rest), for the record')
Ls = sorted(set(c[2] for c in allc)); report([F for _, _, L, F in allc if L <= Ls[min(1, len(Ls) - 1)]], f'short sequences (length up to {Ls[min(1, len(Ls)-1)]})'); report([F for _, _, L, F in allc if L > Ls[min(1, len(Ls) - 1)]], 'longer sequences')
