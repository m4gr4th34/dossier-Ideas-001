"""Idea 93, first look (1 Jan 2027). ONE RUN.
Question: if a search knows nothing about quantum cryptography and is scored only by a key-rate solver, does it find the
protocol people found in 1984 (BB84), and does the solver ever hand it more than BB84's rate?

Setting (the smallest one that is not trivial): two parties share noisy entangled pairs (a Bell pair mixed with white noise,
visibility v = 0.9, which gives 5 percent errors). Each measures in one of two directions in a plane. A PROTOCOL is three
angles: Alice's second direction (her first is fixed as the key direction), and Bob's two directions. The referee is the
open solver QICS 1.1.3 (its quantum key distribution cone): given the correlations the two would observe, it finds the worst
state consistent with them and returns how much of Alice's key an eavesdropper cannot know; the score is that minus the cost
of correcting Bob's errors. BB84 is the point (90, 0, 90) degrees. Textbook rate there: 1 - 2 h(0.05) = 0.427206.

The search gets the score and nothing else. Two searches, 150 evaluations each, five seeds each:
  RANDOM: three angles drawn uniformly.   CLIMB: start random, propose a small change, keep it if the score is higher.
No language model proposes anything here; that third arm of idea 66 is not run.

GUESSES AND PASS MARKS, written before the run (probability that the pass mark is met):
 H1 (0.85) At the BB84 angles the referee returns 0.427206 to within 0.00001.
 H2 (0.80) Over every protocol evaluated (about 1,500), none scores more than 0.00001 above BB84. (If one does, it is a bug
           or an exploit of the model, and that is the finding.)
 H3 (0.60) RANDOM: the median over seeds of the best score is at least 80 percent of BB84's.
 H4 (0.70) CLIMB: the median best score is at least 98 percent of BB84's, and higher than RANDOM's median.
 H5 (0.60) The best protocol found overall IS BB84 to within 10 degrees: Alice's second direction within 10 degrees of
           perpendicular, Bob's first within 10 degrees of Alice's first, Bob's second within 10 degrees of Alice's second.
 H6 (0.50) At least 30 percent of the random protocols score zero or less.
Expected met: 4.05 of 6. What would sink the idea: H2 failing (the referee flatters), or H4 failing badly (a blind climb
cannot even find BB84 in the smallest setting).
"""
import numpy as np, qics, json, time
from qics.vectorize import mat_to_vec
I2=np.eye(2,dtype=complex); Z=np.array([[1,0],[0,-1]],dtype=complex); X=np.array([[0,1],[1,0]],dtype=complex)
sig=lambda th: np.cos(th)*Z+np.sin(th)*X
h=lambda q: 0.0 if q<=0 or q>=1 else -q*np.log2(q)-(1-q)*np.log2(1-q)
V=0.9; BB84=1-2*h((1-V)/2); NEVAL=[0]
def score(alpha,b1,b2):
    NEVAL[0]+=1
    rows=[np.eye(4,dtype=complex)]; rhs=[1.0]
    for a in (0.0,alpha):
        rows.append(np.kron(sig(a),I2)); rhs.append(0.0)
        for b in (b1,b2): rows.append(np.kron(sig(a),sig(b))); rhs.append(V*np.cos(a-b))
    for b in (b1,b2): rows.append(np.kron(I2,sig(b))); rhs.append(0.0)
    A=np.array([mat_to_vec(r).ravel() for r in rows]); bvec=np.array(rhs)
    # drop rows that repeat earlier ones (two equal directions), so the solver gets independent conditions
    keep=[]
    for i in range(len(A)):
        if np.linalg.matrix_rank(A[keep+[i]],tol=1e-9)>len(keep): keep.append(i)
    A=A[keep]; bvec=bvec[keep]
    Afull=np.hstack([np.zeros((len(A),1)),A]); c=np.zeros((Afull.shape[1],1)); c[0]=1.0
    info=qics.Solver(qics.Model(c=c,A=Afull,b=bvec.reshape(-1,1),cones=[qics.cones.QuantKeyDist(4,((2,2),0),iscomplex=True)]),verbose=0).solve()
    if info['sol_status'] not in ('optimal','near_optimal'): return float('nan'), info['sol_status']
    hze=info['d_obj']/np.log(2)   # the dual value: the side that can only underestimate the minimum
    return hze-h((1-V*np.cos(b1))/2), info['sol_status']
t0=time.time(); s_bb,_=score(np.pi/2,0.0,np.pi/2); H1=abs(s_bb-BB84)<=1e-5
allscores=[]; best_overall=(-9,None); res={'random':[], 'climb':[]}; nfail=0; rand_scores=[]
for seed in range(5):
    rng=np.random.default_rng(1000+seed); best=-9
    for k in range(150):
        p=rng.uniform(0,np.pi,3); s,st=score(*p)
        if s!=s: nfail+=1; continue
        allscores.append(s); rand_scores.append(s)
        if s>best: best=s
        if s>best_overall[0]: best_overall=(s,tuple(p),'random')
    res['random'].append(best)
    rng=np.random.default_rng(2000+seed); p=rng.uniform(0,np.pi,3); cur,_=score(*p); cur=-9 if cur!=cur else cur; best=cur
    for k in range(149):
        q=(p+rng.normal(0,0.35*(1-k/149)+0.03,3))%np.pi; s,st=score(*q)
        if s!=s: nfail+=1; continue
        allscores.append(s)
        if s>cur: p,cur=q,s
        if s>best: best=s
        if s>best_overall[0]: best_overall=(s,tuple(q),'climb')
    res['climb'].append(best)
mr=float(np.median(res['random'])); mc=float(np.median(res['climb']))
H2=max(allscores)<=BB84+1e-5; H3=mr>=0.8*BB84; H4=(mc>=0.98*BB84) and (mc>mr)
def dist(a,b):   # distance between two directions that are the same up to a flip of sign, in degrees
    d=abs((a-b)%np.pi); return float(np.degrees(min(d,np.pi-d)))
al,b1,b2=best_overall[1]; d_perp=dist(al,np.pi/2); d_b1=dist(b1,0.0); d_b2=dist(b2,al)
H5=d_perp<=10 and d_b1<=10 and d_b2<=10
frac0=float(np.mean(np.array(rand_scores)<=0)); H6=frac0>=0.30
print('BB84 textbook %.6f ; referee at the BB84 angles %.6f'%(BB84,s_bb))
print('evaluations',NEVAL[0],'; solver did not finish on',nfail,'; seconds %.1f'%(time.time()-t0))
print('RANDOM best per seed',[round(x,4) for x in res['random']],'median %.4f = %.1f percent of BB84'%(mr,100*mr/BB84))
print('CLIMB  best per seed',[round(x,4) for x in res['climb']],'median %.4f = %.1f percent of BB84'%(mc,100*mc/BB84))
print('highest score seen %.6f (BB84 %.6f, difference %+.2e)'%(max(allscores),BB84,max(allscores)-BB84))
print('best protocol found by',best_overall[2],': angles in degrees',[round(float(np.degrees(x)),1) for x in best_overall[1]],'; off BB84 by',round(d_perp,1),round(d_b1,1),round(d_b2,1),'degrees')
print('random protocols scoring zero or less: %.1f percent of %d'%(100*frac0,len(rand_scores)))
met=[H1,H2,H3,H4,H5,H6]; print('H1..H6 met:',[bool(x) for x in met],'=',sum(met),'of 6; expected 4.05')
json.dump(dict(bb84=BB84,at_bb84=s_bb,random=res['random'],climb=res['climb'],best=[float(best_overall[0])]+[float(x) for x in best_overall[1]],frac_zero=frac0,met=[bool(x) for x in met],nfail=nfail),open('idea-093-blind-search-finds-bb84.result.json','w'),indent=1)
