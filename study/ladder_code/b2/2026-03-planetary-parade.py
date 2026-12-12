import numpy as np, itertools
from fractions import Fraction as F
from math import comb
# EXACT: P(6 dirs in open hemisphere) = Wendel; friend sees all w.p. 2^-6; tower cap radius pi/2+eps -> ((1+sin eps)/2)^6
Ph=F(sum(comb(5,k) for k in range(3)),2**5)
alpha=F(1,64)/Ph; beta=F(6,64)/Ph
print('EXACT Ph',Ph,'alpha',alpha,'beta',beta,'(assumes tower-all & not-in-hemisphere is O(eps^2); MC checks)')
rng=np.random.default_rng(2026)
pairs=list(itertools.combinations(range(6),2))
def inhemi(U):
    ok=np.zeros(len(U),bool)
    for i,j in pairs:
        v=np.cross(U[:,i],U[:,j]); d=np.einsum('nkd,nd->nk',U,v)
        d[:,i]=0; d[:,j]=0
        ok|=(d>=-1e-12).all(1)|(d<=1e-12).all(1)
    return ok
def run(N,eps_list):
    U=rng.normal(size=(N,6,3)); U/=np.linalg.norm(U,axis=2,keepdims=True)
    H=inhemi(U); z=U[:,:,2]
    out={'H':H.mean()}
    for e in eps_list:
        T=(z>-np.sin(e)).all(1)
        out[e]=((T&H).sum(), H.sum(), (T&~H).sum())
    return out
eps=[0.0,0.02,0.05,0.1]
tot={e:np.zeros(3) for e in eps}; Hs=[]
for b in range(20):
    o=run(500_000,eps); Hs.append(o['H'])
    for e in eps: tot[e]+=np.array(o[e])
print('MC P(hemisphere)=',np.mean(Hs))
res=[]
for e in eps:
    a,h,bad=tot[e]; p=a/h; se=np.sqrt(p*(1-p)/h); res.append((e,p,se)); print(f'eps={e}: P(tower all | exists)={p:.6f}+-{se:.6f}  first-order pred={1/32+3/16*e:.6f} exact-cap pred={((1+np.sin(e))/2)**6*2:.6f}  bad-frac={bad/1e7:.2e}')
# slope from eps=0.05 vs 0 (same samples -> paired; conservative SE via sum)
for e in (0.05,0.1):
    p0=res[0][1]; pe=[r for r in res if r[0]==e][0]
    print('slope est eps',e,(pe[1]-p0)/e,'+-',np.hypot(pe[2],res[0][2])/e)
