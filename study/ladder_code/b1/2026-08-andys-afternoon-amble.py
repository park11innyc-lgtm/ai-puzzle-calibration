import numpy as np, random, math
from fractions import Fraction
from collections import deque
import scipy.sparse as sp, scipy.sparse.linalg as spl
# ---- rotation systems ----
# Honeycomb (white-hex adjacency graph): vertex (i,j,s). s=0 nbrs (i,j,1),(i-1,j,1),(i,j-1,1); s=1 nbrs (i,j,0),(i+1,j,0),(i,j+1,0)
a1=np.array([math.sqrt(3),0.0]); a2=np.array([math.sqrt(3)/2,1.5]); dlt=np.array([math.sqrt(3)/2,0.5])
def pos(v): i,j,s=v; return i*a1+j*a2+(dlt if s else 0)
def hnbrs(v):
    i,j,s=v
    return [(i,j,1),(i-1,j,1),(i,j-1,1)] if s==0 else [(i,j,0),(i+1,j,0),(i,j+1,0)]
def hrot(v):  # ccw order
    p=pos(v); ns=hnbrs(v)
    for n in ns: assert abs(np.linalg.norm(pos(n)-p)-1)<1e-9
    return sorted(ns,key=lambda n:math.atan2(*(pos(n)-p)[::-1]))
# Tetrahedron (white hexagons of truncated tetrahedron <-> faces of tetrahedron <-> vertices of dual tetrahedron = K4)
T=np.array([[1,1,1],[1,-1,-1],[-1,1,-1],[-1,-1,1]],float)
def trot(k):
    nrm=T[k]/np.linalg.norm(T[k]); others=[m for m in range(4) if m!=k]
    e1=T[others[0]]-T[k]; e1-=e1@nrm*nrm; e1/=np.linalg.norm(e1); e2=np.cross(nrm,e1)
    return sorted(others,key=lambda m:math.atan2((T[m]-T[k])@e2,(T[m]-T[k])@e1))
TR={k:trot(k) for k in range(4)}
def step(rot,u,v,move):  # dart u->v, move in {'B','L','R'} -> new dart v->w
    r=rot(v); k=r.index(u)
    w={'B':u,'L':r[(k+1)%3],'R':r[(k-1)%3]}[move]; return v,w
trotf=lambda k:TR[k]
# sanity: always-left face sizes
def face(rot,u,v):
    d=(u,v); n=0
    while True:
        d=step(rot,*d,'L'); n+=1
        if d==(u,v): return n
o=(0,0,0); print("honeycomb face len",face(hrot,o,hrot(o)[0]),"tetra face len",face(trotf,0,TR[0][0]))
# ---- Rung 1: MC. Walk on honeycomb, mirror turns on tetra. Discover iff tetra says 'home' while honeycomb not home.
rng=random.Random(8)
def trial():
    k=rng.randrange(3); hu,hv=o,hrot(o)[k]; tu,tv=0,TR[0][k]
    while True:
        if tv==0: return hv!=o
        m=rng.choice('BLR'); hu,hv=step(hrot,hu,hv,m); tu,tv=step(trotf,tu,tv,m)
Nmc=2_000_000; d=sum(trial() for _ in range(Nmc)); p=d/Nmc
print("MC p=",p,"+-",(p*(1-p)/Nmc)**0.5)
# ---- Rung 2: build covering map phi: honeycomb -> K4 by dart propagation, check consistency; solve hitting problem.
R=60
phi={o:0}; q=deque()
for k in range(3): q.append(((o,hrot(o)[k]),(0,TR[0][k])))
seen=set()
while q:
    (hu,hv),(tu,tv)=q.popleft()
    if (hu,hv) in seen: continue
    seen.add((hu,hv))
    if hv in phi: assert phi[hv]==tv,"inconsistent covering"
    else: phi[hv]=tv
    if max(abs(hv[0]),abs(hv[1]))>R: continue
    for m in 'BLR': q.append((step(hrot,hu,hv,m),step(trotf,tu,tv,m)))
print("covering consistent on",len(phi),"vertices; fraction mapping to home:",sum(1 for v in phi.values() if v==0)/len(phi))
# h(x)=P_x(hit o before S\{o}); harmonic on interior non-S vertices, 0 outside box (exponentially small effect)
def solve(Rb):
    V=[v for v in phi if max(abs(v[0]),abs(v[1]))<=Rb and phi[v]!=0]
    idx={v:i for i,v in enumerate(V)}; n=len(V)
    A=sp.lil_matrix((n,n)); b=np.zeros(n)
    for v,i in idx.items():
        A[i,i]=1.0
        for w in hnbrs(v):
            if w==o: b[i]+=1/3
            elif w in idx: A[i,idx[w]]-=1/3
    h=spl.spsolve(A.tocsr(),b)
    return sum(h[idx[w]] if w in idx else 0.0 for w in hnbrs(o))/3
for Rb in (10,20,40):
    q_=solve(Rb); print("R=%d  P(return home first)=%.15f  p=%.15f"%(Rb,q_,1-q_))
pp=1-solve(40); print("rational guess:",Fraction(pp).limit_denominator(1000))
