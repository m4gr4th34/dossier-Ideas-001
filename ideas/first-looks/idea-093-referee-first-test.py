"""Track E (groundwork for sprint idea 66), 1 Jan 2027. ONE RUN.
Question: can an open, pip-installable solver (QICS 1.1.3, its quantum key distribution cone) serve as the referee
for a protocol search? First test = does it reproduce textbook asymptotic key rates, and does it refuse to reward a
protocol that checks too little?

PREDICTIONS AND PASS MARKS, written before the run (probability that the pass mark is met):
 P1 (0.80) BB84, entanglement-based, errors Q in Z and X: rate within 1e-4 of 1 - 2 h(Q) at all of Q = 1,3,5,8,10 %.
 P2 (0.75) Six-state, errors Q in Z, X and Y: rate within 1e-4 of 1 - H(1-3Q/2, Q/2, Q/2, Q/2) at the same five Q.
 P3 (0.85) A protocol that checks only the key basis (no X check): the solver gives H(Z|E) <= 1e-4 bits at all five Q,
           so the "rate" is not positive. (The referee must not reward checking too little.)
 P4 (0.60) Four-level, two mutually unbiased bases, total error Q in each: rate within 1e-3 of
           2 - 2 [h(Q) + Q log2(3)] at Q = 2, 5, 10 %.
 P5 (0.70) Every solve ends "optimal" and the dual objective (the side that can only underestimate a minimum) is
           within 1e-6 of the primal in all 18 solves.
Expected number met: 3.70 of 5. A result of 5 of 5 would say the tests were too easy.
What would sink it: P1 or P2 missing by more than 1e-3 (the cone is not computing the textbook quantity as set up here),
or P3 giving a positive rate.
"""
import numpy as np, qics, time, json
from qics.vectorize import mat_to_vec
h=lambda q: 0.0 if q<=0 or q>=1 else -q*np.log2(q)-(1-q)*np.log2(1-q)
H=lambda p: -sum(x*np.log2(x) for x in p if x>0)

def solve(d, errs, Qs):
    """min D(X || Z_A(X)) over states X on C^d (x) C^d with tr(E_i X) = Q_i. Returns H(Z|E) in bits, primal and dual."""
    n=d*d; vn=2*n*n
    rows=[np.eye(n,dtype=complex)]+errs; rhs=[1.0]+list(Qs)
    A=np.zeros((len(rows),1+vn)); 
    for i,E in enumerate(rows): A[i,1:]=mat_to_vec(E.astype(complex)).ravel()
    b=np.array(rhs).reshape(-1,1); c=np.zeros((1+vn,1)); c[0]=1.0
    cones=[qics.cones.QuantKeyDist(n, ((d,d),0), iscomplex=True)]
    info=qics.Solver(qics.Model(c=c,A=A,b=b,cones=cones),verbose=0).solve()
    return info['p_obj']/np.log(2), info['d_obj']/np.log(2), info['sol_status'], info['solve_time']

def errops(d, bases):
    """error projectors for a maximally entangled pair when Alice measures in basis U and Bob in its conjugate."""
    out=[]
    for U in bases:
        ok=np.zeros((d*d,d*d),dtype=complex)
        for k in range(d):
            a=U[:,k]; v=np.kron(a,a.conj()); ok+=np.outer(v,v.conj())
        out.append(np.eye(d*d)-ok)
    return out

I2=np.eye(2,dtype=complex); Hd=np.array([[1,1],[1,-1]],dtype=complex)/np.sqrt(2); Y=np.array([[1,1],[1j,-1j]],dtype=complex)/np.sqrt(2)
F4=np.array([[np.exp(2j*np.pi*j*k/4) for k in range(4)] for j in range(4)])/2.0
res={'solves':[]}; ok5=True; t0=time.time()
def run(name,d,bases,Q,formula):
    global ok5
    p,dv,st,tm=solve(d,errops(d,bases),[Q]*len(bases))
    hq=h(Q) if d==2 else h(Q)+Q*np.log2(d-1)
    rate=p-hq; res['solves'].append(dict(test=name,Q=Q,HZE_primal=p,HZE_dual=dv,status=st,seconds=round(tm,2),rate=rate,textbook=formula,diff=None if formula is None else rate-formula))
    if st!='optimal' or abs(p-dv)>1e-6: ok5=False
    print(f"{name:12s} Q={Q:.2f}  H(Z|E) primal {p:.7f} dual {dv:.7f}  rate {rate:+.6f}  textbook {'' if formula is None else format(formula,'+.6f')}  {st}  {tm:.1f}s")
    return p,rate
Qs=[0.01,0.03,0.05,0.08,0.10]
P1=all(abs(run('BB84',2,[I2,Hd],q,1-2*h(q))[1]-(1-2*h(q)))<=1e-4 for q in Qs)
P2=all(abs(run('six-state',2,[I2,Hd,Y],q,1-H([1-1.5*q,q/2,q/2,q/2]))[1]-(1-H([1-1.5*q,q/2,q/2,q/2])))<=1e-4 for q in Qs)
P3=all(run('Z-only',2,[I2],q,None)[0]<=1e-4 for q in Qs)
P4=all(abs(run('4-level',4,[np.eye(4,dtype=complex),F4],q,2-2*(h(q)+q*np.log2(3)))[1]-(2-2*(h(q)+q*np.log2(3))))<=1e-3 for q in [0.02,0.05,0.10])
P5=ok5
met=[P1,P2,P3,P4,P5]; print('P1..P5 met:',met,'=',sum(met),'of 5; expected 3.70; total time %.1f s'%(time.time()-t0))
res['met']=[bool(x) for x in met]; json.dump(res,open('first_test.result.json','w'),indent=1,default=float)
