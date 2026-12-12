# Blue B nearest side; point on that side equidistant to B,R exists iff |P-B|^2-|P-R|^2 (linear along side) changes sign
# between the side's endpoints, i.e. R closer than B to exactly one endpoint corner (or tie).
import numpy as np, mpmath as mp, sys
def mc(N=10**8, chunk=10**7, seed=2024):
    rng=np.random.default_rng(seed); hits=0
    for _ in range(N//chunk):
        bx,by,rx,ry=rng.random((4,chunk))
        # rotate so nearest side is y=0: distances to sides
        d=np.stack([by,1-by,bx,1-bx]); k=d.argmin(0)
        # endpoints of nearest side
        c1x=np.select([k==0,k==1,k==2,k==3],[0,0,0,1]); c1y=np.select([k==0,k==1,k==2,k==3],[0,1,0,0])
        c2x=np.select([k==0,k==1,k==2,k==3],[1,1,0,1]); c2y=np.select([k==0,k==1,k==2,k==3],[0,1,1,1])
        f1=(bx-c1x)**2+(by-c1y)**2-(rx-c1x)**2-(ry-c1y)**2
        f2=(bx-c2x)**2+(by-c2y)**2-(rx-c2x)**2-(ry-c2y)**2
        hits+=np.count_nonzero(f1*f2<=0)
    p=hits/N; return p, np.sqrt(p*(1-p)/N)
mp.mp.dps=25
def G(r,a,b):
    # int_a^b sqrt(max(0,r^2-x^2)) dx for 0<=a<=b (r<1 so no cap at 1 needed here)
    b=min(b,r); 
    if b<=a: return mp.mpf(0)
    F=lambda x: (x*mp.sqrt(r*r-x*x)+r*r*mp.asin(x/r))/2
    return F(b)-F(a)
def inner(xb,yb):
    # P over R uniform: int_0^1 |h1-h2| dx, h1=sqrt(r1^2-x^2), h2=sqrt(r2^2-(1-x)^2); sign change at x=xb.
    # In region 0<=yb<=xb<=1/2: r1<=1/sqrt2, r2^2=(1-xb)^2+yb^2<=1 so h's never exceed 1 (y<=1 cap inactive).
    r1=mp.sqrt(xb**2+yb**2); r2=mp.sqrt((1-xb)**2+yb**2)
    H1=lambda a,b: G(r1,a,b)                 # int_a^b h1
    H2=lambda a,b: G(r2,1-b,1-a)             # int_a^b h2 via x->1-x
    return (H1(0,xb)-H2(0,xb)) + (H2(xb,1)-H1(xb,1))
def exact():
    # 8-fold symmetry: B in triangle 0<=yb<=xb<=1/2 (area 1/8)
    return 8*mp.quad(lambda xb: mp.quad(lambda yb: inner(xb,yb),[0,xb]),[0,mp.mpf(1)/4,mp.mpf(1)/2])
if __name__=='__main__':
    v=exact(); print("EXACT(quad)=",mp.nstr(v,15))
    p,se=mc(); print("MC=%.6f +- %.6f"%(p,se))
