import random, sys
from fractions import Fraction
import mpmath as mp
# Rung 1: MC
def game(rng):
    q=[1,2,3,4]; best=2.0
    while len(q)>1:
        r=q.pop(0); d=rng.random()
        if d<best: best=d; q.append(r)
    return q[0]
rng=random.Random(12345); N=2_000_000
w=sum(1 for _ in range(N) if game(rng)==4)
p=w/N; print("MC",p,"+-",(p*(1-p)/N)**0.5)
# Rung 2: exact DP, shot n is record w.p. 1/n independently
mp.mp.dps=50
from collections import defaultdict
states={(1,2,3,4):mp.mpf(1)}; n=1; win=defaultdict(lambda:mp.mpf(0))
frac_states={(1,2,3,4):Fraction(1)}; fwin=defaultdict(Fraction)
while states and n<200:
    new=defaultdict(lambda:mp.mpf(0)); fnew=defaultdict(Fraction)
    for q,pr in states.items():
        r=q[0]; rest=q[1:]
        for nq,pp in ((rest+(r,),mp.mpf(1)/n),(rest,1-mp.mpf(1)/n)):
            if pp==0: continue
            if len(nq)==1: win[nq[0]]+=pr*pp
            else: new[nq]+=pr*pp
    if n<=40:
        for q,pr in frac_states.items():
            r=q[0]; rest=q[1:]
            for nq,pp in ((rest+(r,),Fraction(1,n)),(rest,1-Fraction(1,n))):
                if pp==0: continue
                if len(nq)==1: fwin[nq[0]]+=pr*pp
                else: fnew[nq]+=pr*pp
        frac_states=fnew
    states={k:v for k,v in new.items() if v>mp.mpf(10)**-60}; n+=1
print("EXACT P(Darrin)=",mp.nstr(win[4],30), " all:",[mp.nstr(win[i],15) for i in (1,2,3,4)], "sum",mp.nstr(sum(win.values()),30))
print("partial rational through n=40 (float):",float(fwin[4]))
print("identify:",mp.identify(win[4],['e','exp(-1)']), mp.identify(win[4]))
