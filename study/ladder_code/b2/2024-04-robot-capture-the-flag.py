import mpmath as mp, numpy as np
mp.mp.dps=30
# Flag at radius r (density 2r), uniform angle. Erin moves fixed x along flag direction -> Erin dist |r-x|.
# Aaron knows r only; at radius a, wins iff flag within D=|r-x| of him. Best a=sqrt(r^2-D^2) gives arcsin(D/r)/pi; if D>r win w.p.1 (a=0).
def aaron_br_prob(r,x):
    D=abs(r-x); return mp.mpf(1) if D>=r else mp.asin(D/r)/mp.pi
# sanity: brute-force a-optimization at a few points
for r,x in [(0.3,0.5),(0.7,0.5),(0.9,0.2)]:
    D=abs(r-x); f=lambda a: mp.acos(max(-1,min(1,(a*a+r*r-D*D)/(2*a*r))))/mp.pi if a>0 else (1 if r<D else 0)
    print('check',r,x,mp.nstr(max(f(mp.mpf(i)/4000) for i in range(4001)),8),mp.nstr(aaron_br_prob(r,x),8))
def W(x):
    return mp.quad(lambda r:2*r,[0,x/2]) + mp.quad(lambda r:2*r*mp.asin(abs(r-x)/r)/mp.pi,[x/2,x,1])
xs=[mp.mpf(i)/100 for i in range(1,100)]; ws=[W(x) for x in xs]; i=int(np.argmin([float(w) for w in ws]))
xopt=mp.findroot(lambda x: mp.diff(W,x), xs[i])
Wopt=W(xopt); print('EXACT x*=',mp.nstr(xopt,15),' P(Aaron)=',mp.nstr(Wopt,15),' cand 0.1661864865')
print('boundary check W(1)=',mp.nstr(W(1),12))
# MC at x*: simulate the actual geometric process with Aaron at the BR point
rng=np.random.default_rng(424); N=20_000_000; X=float(xopt); tot=0; wins=0
for _ in range(4):
    n=N//4; r=np.sqrt(rng.random(n)); th=rng.random(n)*2*np.pi
    fx,fy=r*np.cos(th),r*np.sin(th)
    ex,ey=X*np.cos(th),X*np.sin(th)
    D=np.abs(r-X); a=np.where(D>=r,0.0,np.sqrt(np.maximum(r*r-D*D,0)))
    ph=rng.random(n)*2*np.pi; ax,ay=a*np.cos(ph),a*np.sin(ph)   # Aaron direction random (doesn't know angle)
    wins+=(np.hypot(ax-fx,ay-fy)<np.hypot(ex-fx,ey-fy)).sum(); tot+=n
p=wins/tot; print('MC P(Aaron)=',p,'+-',np.sqrt(p*(1-p)/tot))
