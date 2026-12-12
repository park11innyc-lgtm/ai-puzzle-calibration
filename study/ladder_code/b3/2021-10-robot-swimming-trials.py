import numpy as np, sys
from fractions import Fraction
from math import comb
sys.path.insert(0,'.')
from swim_common import run_process
def Pempty(balls,N):  # P(at least one of N boxes empty), exact
    return sum(Fraction((-1)**(k+1)*comb(N,k)*(N-k)**balls, N**balls) for k in range(1,N+1))
# Rung 2: best deviation vs all-discrete = full-support spread, wins iff some race empty of the 3N-1 discrete robots
for N in range(1,12):
    pe=Pempty(3*N-1,N); print(N, float(pe), pe>Fraction(1,3))
N=8; pe=Pempty(23,8); print("EXACT N=8 p =",pe, "%.10f"%float(pe))
# Rung 1: MC with full process, 23 discrete + me spreading 1/8 each (also me discrete as control)
rng=np.random.default_rng(2021)
T=0; w_s=0; w_d=0; CH=100000
for ch in range(30):
    races=rng.integers(0,8,(CH,23))
    bids=np.zeros((CH,24,8)); bids[np.arange(CH)[:,None],np.arange(23)[None,:],races]=1.0
    b2=bids.copy()
    bids[:,23,:]=1/8
    w_s+=run_process(bids,rng)[:,23].sum()
    b2[np.arange(CH),23,rng.integers(0,8,CH)]=1.0
    w_d+=run_process(b2,rng)[:,23].sum()
    T+=CH
for nm,w in (("spread",w_s),("discrete",w_d)):
    ph=w/T; print("MC",nm,ph,"+-",np.sqrt(ph*(1-ph)/T))
