import numpy as np
from fractions import Fraction
from math import comb
types=list(range(2,13)); M=sum(types)  # 77 non-partridge
# Rung 2: partridge position uniform in 0..77 -> m figurines before = uniform m-subset of the 77
def count_le(t):  # poly coeffs: # of m-subsets with all type counts <= t
    poly=[1]
    for k in types:
        f=[comb(k,j) if j<=t else 0 for j in range(k+1)]
        new=[0]*(len(poly)+k)
        for i,a in enumerate(poly):
            if a:
                for j,b in enumerate(f):
                    if b: new[i+j]+=a*b
        poly=new
    return poly
E=Fraction(0)
polys={t:count_le(t) for t in range(0,13)}
for m in range(0,M+1):
    tot=comb(M,m)
    # E[max]=sum_{t>=0} P(max>t) = sum_t (1 - cnt_le(t)/tot)
    E+=Fraction(1,78)*sum(1-Fraction(polys[t][m],tot) for t in range(0,12))
print("EXACT E[n] =",E,"=",f"{float(E):.12f}")
# Rung 1: MC
rng=np.random.default_rng(2021)
labels=np.concatenate([np.full(k,k) for k in range(1,13)])
s=0.0;s2=0.0;N=0
for _ in range(100):
    B=100_000
    keys=rng.random((B,78)); pos=keys[:,0][:,None]  # label index0 is partridge
    before=keys<pos
    mx=np.zeros(B)
    for k in types:
        idx=np.where(labels==k)[0]
        mx=np.maximum(mx,before[:,idx].sum(axis=1))
    s+=mx.sum(); s2+=(mx**2).sum(); N+=B
mean=s/N; sd=(s2/N-mean**2)**0.5
print("MC",mean,"+-",sd/N**0.5)
