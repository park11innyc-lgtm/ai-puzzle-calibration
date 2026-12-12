import numpy as np, mpmath as mp
# Low-density limit: loss per trip = z * sum over same-lane pairs (slower u, faster v)
#  of [#meetings] * loss(u). #meetings for trips of length N: N^2(1/u-1/v) per unit z (bulk; edge effects O(N)).
# loss(u) = (u-a)^2 in fast lane (u>=a), u^2 in slow lane (u<a).
mp.mp.dps=40
def L(a):
    slow=mp.quad(lambda u: u**2*mp.quad(lambda v:1/u-1/v,[u,a]),[1,a])
    fast=mp.quad(lambda u:(u-a)**2*mp.quad(lambda v:1/u-1/v,[u,2]),[a,2])
    return slow+fast
# closed-form inner integral: int_u^b (1/u-1/v)dv = (b-u)/u - ln(b/u)
def Lc(a):
    s=mp.quad(lambda u:u**2*((a-u)/u-mp.log(a/u)),[1,a])
    f=mp.quad(lambda u:(u-a)**2*((2-u)/u-mp.log(2/u)),[a,2])
    return s+f
dL=lambda a: mp.diff(Lc,a)
astar=mp.findroot(dL,1.18)
print("EXACT argmin a* =",mp.nstr(astar,20),"  L(a*)=",mp.nstr(Lc(astar),15), " check L==Lc:",mp.nstr(L(astar)-Lc(astar),5))
for a in (1.17,1.1768,astar,1.18): print("  L(%s)=%s"%(mp.nstr(a,12),mp.nstr(Lc(a),15)))
# Rung 1: MC, geometric simulation of Poisson trips in space-time (no formula for meeting rate used).
# Fix a reference car B (speed v, start (0,0), length N); sample other car A uniformly in a bounding box of start points,
# test true segment intersection; slower car of the pair pays loss. Loss per trip (as slower car) estimated by symmetry:
# E[loss per trip] / z = E_{pairs}[ 1{intersect, same lane} * loss(slower) ] * boxArea  (each meeting charged once to its slower car)
rng=np.random.default_rng(7)
N=1.0
def seg_hit(xa,ta,u,v):
    # B: x=v t, t in [0,N/v]; A: x = xa + u (t-ta), t in [ta, ta+N/u]
    # meeting time: v t = xa + u(t-ta) -> t=(xa-u ta)/(v-u)
    t=(xa-u*ta)/(v-u)
    return (t>=0)&(t<=N/v)&(t>=ta)&(t<=ta+N/u)
grid=np.array([1.15,1.16,1.17,1.175,1.18,1.185,1.19,1.20])
M=20_000_000; acc=np.zeros(len(grid)); acc2=np.zeros(len(grid)); n=0
for _ in range(10):
    v=rng.uniform(1,2,M); u=rng.uniform(1,2,M)
    xa=rng.uniform(-N,N,M); ta=rng.uniform(-N,N,M)   # box area 4N^2 contains all hitting starts
    hit=seg_hit(xa,ta,u,v)
    lo=np.minimum(u,v); hi=np.maximum(u,v)
    for i,a in enumerate(grid):
        same=((lo>=a)&(hi>=a))|((lo<a)&(hi<a))
        loss=np.where(lo>=a,(lo-a)**2,lo**2)
        val=hit*same*loss*4*N*N
        acc[i]+=val.sum(); acc2[i]+=(val**2).sum()
    n+=M
mean=acc/n; se=np.sqrt(acc2/n-mean**2)/np.sqrt(n)
for a,m,s in zip(grid,mean,se): print("MC L(%.4f)=%.6f +- %.6f  formula=%.6f"%(a,m,s,float(Lc(a))))
# differences with common random numbers are what locate the min; fit parabola
c=np.polyfit(grid,mean,2); print("MC parabola argmin:",-c[1]/(2*c[0]))
# independent analytic derivative check
mp.mp.dps=50
def dLa(a):
    s=(a**2-1)/2-(a**3-1)/(3*a)
    f=-2*mp.quad(lambda u:(u-a)*((2-u)/u-mp.log(2/u)),[a,2])
    return s+f
print("analytic-derivative root:",mp.nstr(mp.findroot(dLa,1.177),25))
