import numpy as np
from fractions import Fraction
from math import comb
D=365
# Rung 2: exact P(all covered | n) = sum_k (-1)^k C(D,k) (D-k)^n / D^n, exact integers
def cover_num(n): return sum((-1)**k*comb(D,k)*(D-k)**n for k in range(D+1))
def P(n): return Fraction(cover_num(n), D**n)
lo,hi=365,5000
while lo<hi:
    m=(lo+hi)//2
    if 2*cover_num(m)>D**m: hi=m
    else: lo=m+1
print("EXACT smallest n with P>1/2:",lo, "P(n-1)=",float(P(lo-1)),"P(n)=",float(P(lo)))
# Rung 1: MC of collector time T as sum of geometrics; P(T<=n)
rng=np.random.default_rng(20170301)
probs=(D-np.arange(D))/D
tot=0; c86=0; c87=0; Ts=[]
for _ in range(20):
    T=rng.geometric(probs,size=(500_000,D)).sum(axis=1)
    c86+=(T<=2286).sum(); c87+=(T<=2287).sum(); tot+=T.size
for n,c in ((2286,c86),(2287,c87)):
    p=c/tot; print("MC P(T<=%d)=%.5f +- %.5f"%(n,p,(p*(1-p)/tot)**0.5))
