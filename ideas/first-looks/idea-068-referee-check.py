#!/usr/bin/env python3
"""Idea 68 groundwork: an exact referee for linear-optical Bell measurements, smallest case.

Four modes (aH, aV, bH, bV), two photons, no extra photons. For a mode unitary U the script
computes the photon-count pattern probabilities for the four Bell states and adds up, with
weight 1/4 each, the probability of patterns that only one Bell state can produce. That sum
is the success probability of an unambiguous Bell measurement with number-resolving detectors.

PREDICTIONS, written before the script was run:
 P1. The textbook scheme (a 50:50 beam splitter between a and b, the same for both
     polarisations) scores exactly 0.5.
 P2. None of 1,000 Haar-random unitaries scores above 0.5 (the proven limit without extra photons).
 P3. Nearly all random unitaries score 0 (at most 10 of 1,000 above zero): the score has
     no slope to climb, which is why a search over structured schemes is needed.
This checks the referee, not the idea.
"""
import numpy as np, itertools
rng=np.random.default_rng(68)
m=4
pairs=[(j,k) for j in range(m) for k in range(j,m)]
def amps(U,i1,i2):
    out=[]
    for j,k in pairs:
        if j==k: out.append(np.sqrt(2)*U[j,i1]*U[j,i2])
        else: out.append(U[j,i1]*U[k,i2]+U[k,i1]*U[j,i2])
    return np.array(out)
def score(U,tol=1e-9):
    aH,aV,bH,bV=0,1,2,3
    HH=amps(U,aH,bH); VV=amps(U,aV,bV); HV=amps(U,aH,bV); VH=amps(U,aV,bH)
    states=[(HH+VV)/np.sqrt(2),(HH-VV)/np.sqrt(2),(HV+VH)/np.sqrt(2),(HV-VH)/np.sqrt(2)]
    P=np.abs(np.array(states))**2
    assert np.allclose(P.sum(axis=1),1,atol=1e-9)
    s=0.0
    for c in range(P.shape[1]):
        nz=P[:,c]>tol
        if nz.sum()==1: s+=0.25*P[nz,c][0]
    return s
bs=np.array([[1,1],[1,-1]])/np.sqrt(2)
U=np.zeros((4,4),complex); U[np.ix_([0,2],[0,2])]=bs; U[np.ix_([1,3],[1,3])]=bs
print(f"P1 textbook scheme: {score(U):.6f}")
def haar(n):
    z=(rng.normal(size=(n,n))+1j*rng.normal(size=(n,n)))/np.sqrt(2); q,r=np.linalg.qr(z); d=np.diag(r); return q*(d/np.abs(d))
sc=[score(haar(4)) for _ in range(1000)]
print(f"P2 largest score among 1,000 Haar-random unitaries: {max(sc):.6f}")
print(f"P3 random unitaries scoring above zero: {sum(s>0 for s in sc)} of 1000")
