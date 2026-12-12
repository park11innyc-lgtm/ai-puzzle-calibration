# Robot weightlifting: work in success-prob space q=p(w) (q smaller = heavier). Seeds pick 3,2,1.
import numpy as np, mpmath as mp
from scipy.optimize import brentq, minimize_scalar
mp.mp.dps=30
def outcomes(m,M):
    D=1-(1-m)**2*(1-M); H=(m/D,(1-m)*m/D,(1-m)**2*M/D)        # P1 just heavier than m
    D=1-(1-m)*(1-M)**2; Mi=((1-m)*M/D,m/D,(1-m)*(1-M)*M/D)    # P1 just heavier than M
    L=((1-m)*(1-M),m,(1-m)*M)                                 # P1 at weight 0 (q=1)
    return [H,Mi,L]
def p1vals(a,y):
    m,M=min(a,y),max(a,y); return [t[0] for t in outcomes(m,M)]
def pay(a,y,i):
    m,M=min(a,y),max(a,y); t=outcomes(m,M)[i]
    return (t[1],t[2]) if y<a else (t[2],t[1])   # (P2,P3)
def best_p2(a,n=4000):
    best=(-1,None,None,None)
    for lo,hi in [(1e-9,a-1e-12),(a+1e-12,1-1e-12)]:
        ys=np.linspace(lo,hi,n)
        ch=np.array([int(np.argmax(p1vals(a,y))) for y in ys])
        # piece boundaries
        bnds=[lo]
        for k in range(n-1):
            if ch[k]!=ch[k+1]:
                i,j=ch[k],ch[k+1]
                f=lambda y: p1vals(a,y)[i]-p1vals(a,y)[j]
                bnds.append(brentq(f,ys[k],ys[k+1],xtol=1e-15))
        bnds.append(hi)
        for k in range(len(bnds)-1):
            l,h=bnds[k],bnds[k+1]; mid=(l+h)/2; i=int(np.argmax(p1vals(a,mid)))
            r=minimize_scalar(lambda y:-pay(a,y,i)[0],bounds=(l,h),method='bounded',options={'xatol':1e-13})
            for y in [l,h,r.x]:
                p2,p3=pay(a,y,i)
                if p2>best[0]+1e-13: best=(p2,p3,y,i)
    return best
if __name__=='__main__':
    res=[]
    for a in np.linspace(0.2,0.45,51):
        b=best_p2(a); res.append((b[1],a)); print(f"{a:.4f} P2={b[0]:.6f} P3={b[1]:.6f} y={b[2]:.6f} P1choice={b[3]}")
    # NOTE grid piece-detection misses P1-choice slivers narrower than grid spacing near the triple point;
    # the switch is located exactly below (exact_switch). Check other local peaks stay below it:
    for a in np.linspace(0.42,0.44,41):
        b=best_p2(a,20000); print(f"  scan {a:.4f} P3={b[1]:.6f}")

# ---- high precision switch point (mpmath) ----
def exact_switch():
    def H(m,M): return m/(1-(1-m)**2*(1-M))
    def Mi(m,M): return (1-m)*M/(1-(1-m)*(1-M)**2)
    def L(m,M): return (1-m)*(1-M)
    def y1(a): return mp.findroot(lambda y: Mi(a,y)-L(a,y), mp.mpf('0.436'))   # P2 above a, P1 indifferent Mid/L
    def y2(a): return mp.findroot(lambda y: H(a,y)-Mi(a,y), mp.mpf('0.4428'))  # P2 above a, P1 indifferent H/Mid
    def v1(a): return (1-a)*y1(a)
    def v2(a):
        y=y2(a); D=1-(1-a)**2*(1-y); return (1-a)**2*y/D
    astar=mp.findroot(lambda a: v1(a)-v2(a), mp.mpf('0.28686'))
    y=y1(astar); yy=y2(astar)
    return astar, y, yy, v1(astar), H(astar,y), Mi(astar,y), L(astar,y), H(astar,yy), Mi(astar,yy), L(astar,yy)
if __name__=='__main__':
    r=exact_switch()
    print("a*=",mp.nstr(r[0],15),"y1=",mp.nstr(r[1],12),"y2=",mp.nstr(r[2],12),"P2=",mp.nstr(r[3],12))
    print("P1 vals at y1 (H,Mid,L):",[mp.nstr(v,12) for v in r[4:7]]," at y2:",[mp.nstr(v,12) for v in r[7:10]])
    # MC sub-claim: win prob of seed 3 at q3=a*, q2=y1-eps, q1=1 (P1's L response)
    rng=np.random.default_rng(12345); N=4_000_000
    q=np.array([float(r[0]),float(r[1])-1e-9,1.0])  # q3,q2,q1 ; order heavy->light = q3,q2,q1
    win=np.zeros(3); rem=np.ones(N,bool); idx=np.arange(N)
    out=np.full(N,-1)
    while rem.any():
        k=idx[rem]; s=rng.random((k.size,3))<q
        w=np.where(s[:,0],0,np.where(s[:,1],1,np.where(s[:,2],2,-1)))
        out[k]=w; rem[k]=w<0
    p3=(out==0).mean(); print("MC P(seed3 wins)=%.6f +- %.6f"%(p3,np.sqrt(p3*(1-p3)/N)))
