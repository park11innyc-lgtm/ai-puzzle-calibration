# f(x)=P(R1 wins | marker x, R1 to pull), g(x)=same with R2 to pull, x in [-1/2,1/2].
# f(x)=(x+1/2)+int_x^{1/2} g, g(x)=int_{-1/2}^x f  => f'=1-g, g'=f, g(-1/2)=0, f(1/2)=1.
# With t=x+1/2: f=A cos t+B sin t, g=1-f'; B=1, A=(1-sin1)/cos1. Solve f(t)=1/2 (R1 pulls first).
import numpy as np, mpmath as mp
mp.mp.dps=30
A=(1-mp.sin(1))/mp.cos(1)
f=lambda t: A*mp.cos(t)+mp.sin(t)
t=mp.findroot(lambda t: f(t)-mp.mpf(1)/2, 0.2); x=t-mp.mpf(1)/2
print("closed form x0 (R1 pulls first) =",mp.nstr(x,15))
# independent numerical check: discretize integral equations (Nystrom, trapezoid) and iterate
n=4001; xs=np.linspace(-.5,.5,n); h=xs[1]-xs[0]
F=np.full(n,.5); G=np.full(n,.5)
for _ in range(3000):
    cg=np.concatenate([[0],np.cumsum((G[1:]+G[:-1])/2*h)]); Fn=(xs+.5)+(cg[-1]-cg)
    cf=np.concatenate([[0],np.cumsum((F[1:]+F[:-1])/2*h)]); Gn=cf
    if max(abs(Fn-F).max(),abs(Gn-G).max())<1e-15: break
    F,G=Fn,Gn
from scipy.interpolate import interp1d; from scipy.optimize import brentq
print("Nystrom x0 =",brentq(lambda z: np.interp(z,xs,F)-.5,-.5,.5))
print("check candidate: f at -0.1508874 =",mp.nstr(f(mp.mpf('-0.1508874')+mp.mpf(.5)),10),"; g at it =",mp.nstr(1-(-A*mp.sin(mp.mpf('-0.1508874')+.5)+mp.cos(mp.mpf('-0.1508874')+.5)),10))
def mc(x0,N=4_000_000,seed=21):
    rng=np.random.default_rng(seed); x=np.full(N,float(x0)); res=np.zeros(N,np.int8); alive=np.ones(N,bool); turn=1
    while alive.any():
        i=np.nonzero(alive)[0]; x[i]+=turn*rng.random(i.size)
        w=x[i]>0.5; l=x[i]<-0.5; res[i[w]]=1; res[i[l]]=-1; alive[i[w|l]]=False; turn=-turn
    p=(res==1).mean(); return p,np.sqrt(p*(1-p)/N)
for x0 in [x,mp.mpf('-0.1508874')]:
    p,se=mc(x0); print("MC P(R1 wins) start %s: %.5f +- %.5f"%(mp.nstr(x0,8),p,se))
