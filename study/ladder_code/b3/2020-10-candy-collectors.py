import numpy as np, itertools
from fractions import Fraction
from math import factorial as f
# Rung 2: enumerate all 5x5 count matrices with row/col sums 5
comps=[c for c in itertools.product(range(6),repeat=5) if sum(c)==5]
num=0
def ok(M):
    for c in range(5):
        if not any(all(M[c][t]>M[d][t] for d in range(5) if d!=c) for t in range(5)): return False
    return True
def rec(rows,colrem):
    global num
    if len(rows)==4:
        last=tuple(colrem)
        M=rows+[last]
        if ok(M):
            w=1
            for r in M:
                w*=f(5)
                for x in r: w//=1; 
            w=1
            for r in M:
                d=1
                for x in r: d*=f(x)
                w*=f(5)//d
            num+=w
        return
    for c in comps:
        if all(c[i]<=colrem[i] for i in range(5)):
            rec(rows+[c],[colrem[i]-c[i] for i in range(5)])
rec([],[5]*5)
tot=f(25)//f(5)**5
P=Fraction(num,tot)
print("EXACT",P,float(P))
cand=Fraction(318281087,8016470462); print("cand",float(cand),"match",P==cand)
# Rung 1: MC
rng=np.random.default_rng(12345)
T=2_000_000; hits=0
deck=np.repeat(np.arange(5),5)
for ch in range(20):
    n=T//20
    perm=np.argsort(rng.random((n,25)),axis=1)
    cards=deck[perm].reshape(n,5,5)  # child, 5 cards
    cnt=np.stack([(cards==t).sum(axis=2) for t in range(5)],axis=2) # n,child,type
    good=np.ones(n,bool)
    for c in range(5):
        others=np.delete(cnt,c,axis=1).max(axis=1)  # n,type
        good&=(cnt[:,c,:]>others).any(axis=1)
    hits+=good.sum()
ph=hits/T; se=np.sqrt(ph*(1-ph)/T)
print("MC",ph,"+-",se,"z",(ph-float(cand))/se)
