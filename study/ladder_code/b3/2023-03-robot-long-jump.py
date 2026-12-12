import numpy as np, mpmath as mp
mp.mp.dps=30
# Opponent threshold t (jump at first position >= t). Score Y: atom at 0 mass c0; density g on [t,2).
def model(t):
    et=mp.e**t; c0=1-(1-t)*et
    def F(y):  # P(Y<=y) for y>=0
        if y<t: return c0
        if y<1: return c0+et*(y-t)**2/2
        a=c0+et*(1-t)**2/2
        if y<1+t: return a+et*(1-t)*(y-1)
        b=a+et*(1-t)*t
        if y<2: return b+et*((1-t)**2-(2-y)**2)/2
        return mp.mpf(1)
    G=lambda z: 2*F(z)-1
    G0=-(1-c0)
    def J(x): return mp.quad(G,sorted(set([x,t,1,1+t,2,x+1])&set(v for v in [x,t,1,1+t,2,x+1] if x<=v<=x+1)) )
    return c0,G,G0,J
def h(t):
    c0,G,G0,J=model(t)
    return J(t)-mp.quad(J,[t,1])-t*G0
t=mp.findroot(h,mp.mpf('0.5'))
c0=1-(1-t)*mp.e**t
print("t*=",mp.nstr(t,20)," P(score 0)=",mp.nstr(c0,20)," cand 0.114845885")
# Verify best response to t* by grid DP (no threshold assumption): V(x)=max(J(x), W(x)), W(x)=int_0^{1-x}V(x+u)du + x*G0
_,G,G0,J=model(t)
n=4000; xs=np.linspace(0,1,n+1); h_=1/n
Jv=np.array([float(J(mp.mpf(x))) for x in xs[::10]]); Jv=np.interp(xs,xs[::10],Jv)
V=np.zeros(n+1); W=np.zeros(n+1); cum=0.0  # cum = int_x^1 V
for i in range(n,-1,-1):
    W[i]=cum+xs[i]*float(G0); V[i]=max(Jv[i],W[i])
    if i>0: cum+=h_*(V[i]+max(Jv[i-1],W[i]))/2  # trapezoid approx
jump=Jv>=W; sw=np.nonzero(np.diff(jump.astype(int)))[0]
print("grid best-response switches at x=",xs[sw], " (expect single switch at t*)")
print("value at start (should be ~0 in symmetric eq):",V[0], "-> using wait at 0:",W[0])
# Rung 1 MC: simulate attempts with threshold t*
rng=np.random.default_rng(2023); T=10_000_000; tf=float(t)
pos=np.zeros(T); act=np.ones(T,bool)
while act.any():
    i=np.nonzero(act)[0]; pos[i]+=rng.random(i.size); act[i]=pos[i]<tf
crash=pos>1; m=crash.mean(); print("MC P0",m,"+-",np.sqrt(m*(1-m)/T))
# MC check of equilibrium: deviator thresholds vs t*, E[sign(X-Y)]
score=np.where(crash,0,pos+rng.random(T))
def sc(th,T2=4_000_000):
    p=np.zeros(T2); a=np.ones(T2,bool)
    while a.any():
        i=np.nonzero(a)[0]; p[i]+=rng.random(i.size); a[i]=p[i]<th
    return np.where(p>1,0,p+rng.random(T2))
for th in (tf-0.1,tf,tf+0.1):
    x=sc(th); y=score[:x.size]; d=np.sign(x-y); print("dev th",round(th,4),"E sign",d.mean(),"+-",d.std()/np.sqrt(d.size))
