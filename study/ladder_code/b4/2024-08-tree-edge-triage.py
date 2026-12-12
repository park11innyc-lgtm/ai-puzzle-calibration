# Aaron (even depth) needs an A-edge to a Beren node he wins; Beren node: both child edges A and both subtrees Aaron-wins.
# a=P(Aaron wins | Aaron to move) = 1-(1-p*b)^2, b=(p*a)^2. Aaron wins iff wins every depth-N game; prob = lim of iteration from 1.
import numpy as np, mpmath as mp
mp.mp.dps=40
def iterate(p,N):
    a=mp.mpf(1)  # depth-0 remaining: Aaron trivially wins
    for _ in range(N):
        b=(p*a)**2; a=1-(1-p*b)**2
    return a
def limit_val(p):
    return iterate(mp.mpf(p),20000)
# exact threshold: fixed pts of a=2p^3a^2-p^6a^4 -> p^6 a^3-2p^3 a+1=0 has root in (0,1] iff min<=0.
pc=mp.cbrt(mp.mpf(27)/32)
print("pc=(27/32)^(1/3)=",mp.nstr(pc,15))
for p in [pc-mp.mpf('1e-6'),pc+mp.mpf('1e-6'),pc*(1+mp.mpf('1e-12'))]:
    print("p=",mp.nstr(p,15)," limit win prob=",mp.nstr(limit_val(p),10))
# bisection on numeric iteration (independent of algebra)
lo,hi=mp.mpf('0.9'),mp.mpf('0.99')
for _ in range(45):
    mid=(lo+hi)/2
    if limit_val(mid)>mp.mpf('0.5'): hi=mid
    else: lo=mid
print("bisected threshold ~",mp.nstr(hi,12))
# MC sub-claim: depth-N game on random tree at p=0.96, compare with iterate(p,N)
def mc(p,N,trials,seed=7):
    rng=np.random.default_rng(seed); wins=0
    for _ in range(trials):
        # leaves level N: value 1. go up. edges at level k: 2^k edges
        val=np.ones(2**N,bool)
        for d in range(N-1,-1,-1):
            lab=rng.random(2**(d+1))<p
            ok=(val&lab).reshape(-1,2)
            val=ok.any(1) if d%2==0 else ok.all(1)
        wins+=val[0]
    return wins/trials
p=0.96; N=14; T=200000
est=mc(p,N,T); se=np.sqrt(est*(1-est)/T)
print("MC p=0.96 depth14: %.5f +- %.5f ; DP: %s"%(est,se,mp.nstr(iterate(mp.mpf(p),N//2),8)))
