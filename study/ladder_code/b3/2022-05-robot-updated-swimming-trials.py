import numpy as np, sys, mpmath as mp
from fractions import Fraction
from math import comb
sys.path.insert(0,'.')
from swim_common import run_process
mp.mp.dps=40
R,N=24,8
def Edist(D,N=8):  # exact distribution of #empty races when D robots pick races uniformly (occupancy DP)
    dist={0:Fraction(1)}  # number of occupied races
    for _ in range(D):
        nd={}
        for j,pr in dist.items():
            nd[j]=nd.get(j,0)+pr*Fraction(j,N)
            if j<N: nd[j+1]=nd.get(j+1,0)+pr*Fraction(N-j,N)
        dist=nd
    return {N-j:pr for j,pr in dist.items()}
ED={D:Edist(D) for D in range(0,25)}
# Symmetric-share payoffs conditional on K = # non-discrete among the other 23
def Ud_K(K):  # I am discrete; D = 24-K discrete total
    D=24-K; return sum(pr*Fraction(8-E+max(E-K,0),D) for E,pr in ED[D].items())
def Us_K(K):  # I am non-discrete (full support); D = 23-K discrete; K+1 non-discrete fill min(E,K+1)
    D=23-K; return sum(pr*Fraction(min(E,K+1),K+1) for E,pr in ED[D].items())
dK=[Us_K(K)-Ud_K(K) for K in range(24)]
print("Delta_K (Us-Ud) K=0..3:",[float(x) for x in dK[:4]])
def f(p):
    q=1-p
    return sum(mp.binomial(23,K)*q**K*p**(23-K)*mp.mpf(dK[K].numerator)/dK[K].denominator for K in range(24))
pstar=mp.findroot(f,mp.mpf('0.9995'))
print("EXACT p* =",mp.nstr(pstar,15), " cand 0.999560")
# check uniqueness on (0,1)
xs=np.linspace(0.001,0.99999,2000); sg=[mp.sign(f(mp.mpf(x))) for x in xs]
print("sign changes:",sum(1 for a,b in zip(sg,sg[1:]) if a!=b))
# Rung 1 MC: full greedy process, verify conditional payoffs Ud_K, Us_K for K=0,1,2 with non-discrete = Dirichlet(1..1) full support
rng=np.random.default_rng(2022)
def sim(K,me_disc,T):
    CH=100000; w=0; n=0
    while n<T:
        bids=np.zeros((CH,24,8))
        nd=23-K  # discrete others: robots 0..nd-1 ; K non-discrete others nd..22 ; me = robot 23
        races=rng.integers(0,8,(CH,nd))
        bids[np.arange(CH)[:,None],np.arange(nd)[None,:],races]=1.0
        for r in range(nd,23): bids[:,r,:]=rng.dirichlet(np.ones(8),CH)
        if me_disc: bids[np.arange(CH),23,rng.integers(0,8,CH)]=1.0
        else: bids[:,23,:]=rng.dirichlet(np.ones(8),CH)
        w+=run_process(bids,rng)[:,23].sum(); n+=CH
    ph=w/n; return ph,np.sqrt(ph*(1-ph)/n)
res={}
for K in (0,1,2):
    for md in (True,False):
        T=4_000_000 if K==0 else 1_000_000
        ph,se=sim(K,md,T); ex=float(Ud_K(K) if md else Us_K(K)); res[(K,md)]=(ph,se)
        print(f"K={K} {'disc' if md else 'spread'} MC {ph:.5f}+-{se:.5f} exact {ex:.5f} z={(ph-ex)/se:.2f}")
# MC-based p: replace Delta_0..2 by MC estimates, propagate SE by resampling
draws=[]
g=np.random.default_rng(7)
for _ in range(2000):
    d=[ (res[(K,False)][0]+g.normal()*res[(K,False)][1]) - (res[(K,True)][0]+g.normal()*res[(K,True)][1]) for K in (0,1,2)]
    dd=[mp.mpf(x) for x in d]+[mp.mpf(dK[K].numerator)/dK[K].denominator for K in range(3,24)]
    fn=lambda p: sum(mp.binomial(23,K)*(1-p)**K*p**(23-K)*dd[K] for K in range(24))
    try: draws.append(float(mp.findroot(fn,mp.mpf('0.9995'))))
    except Exception: pass
draws=np.array(draws); print("MC p:",draws.mean(),"+-",draws.std(), "n",len(draws))
