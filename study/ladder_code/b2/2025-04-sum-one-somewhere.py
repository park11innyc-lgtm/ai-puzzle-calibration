import numpy as np, mpmath as mp
mp.mp.dps=40
# EXACT: iterate recursions from 1 (survival = largest fixed point), solve B(p)=1/2 by root-finding
def B_of_p(p, n=20000):
    A=mp.mpf(1); B=mp.mpf(1)
    for _ in range(n):
        A,B = p*(1-(1-A)**2), p*(1-(1-B)**2)+(1-p)*(1-(1-A)**2)
    return B
# fixed points directly (no iteration bias): A=2-1/p, B = largest root of B = p(2B-B^2)+(1-p)A(2-A)
def B_fp(p):
    A=2-1/p; c=(1-p)*A*(2-A)
    # p B^2 + (1-2p) B - c = 0
    a,b=p,1-2*p
    return (-b+mp.sqrt(b*b+4*a*c))/(2*a)
p=mp.findroot(lambda p: B_fp(p)-mp.mpf(1)/2, 0.53)
print('EXACT p =',mp.nstr(p,20),' iter-check B=',mp.nstr(B_of_p(p,4000),12))
print('cubic at p:',mp.nstr(3*p**3-10*p**2+12*p-4,5), ' other cubic roots:',mp.polyroots([3,-10,12,-4]))
# MC: two-type branching process, cap population (success when pop>K), p = candidate
pc=0.5306035754; rng=np.random.default_rng(7); N=2_000_000; K=400
r=rng.random(N)<pc
n0=r.astype(np.int64); n1=(~r).astype(np.int64)
alive=np.ones(N,bool); succ=np.zeros(N,bool)
for d in range(5000):
    idx=np.where(alive)[0]
    if idx.size==0: break
    a0=n0[idx]; a1=n1[idx]
    z0=rng.binomial(2*a0,pc); z1=(2*a0-z0)+rng.binomial(2*a1,pc)
    n0[idx]=z0; n1[idx]=z1
    dead=(z0+z1)==0; big=(z0+z1)>K
    succ[idx[big]]=True; alive[idx[dead|big]]=False
print('MC depth',d,'unresolved',alive.sum())
m=succ.mean(); print('MC P(exists) at candidate p:',m,'+-',np.sqrt(m*(1-m)/N))
