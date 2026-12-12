# Soccer ball hexagons = faces of icosahedron; adjacency = shared edge (dodecahedral graph, 20 nodes, 3-regular).
# Kitchen: white hexagons of a 3-coloured hexagonal tiling form the honeycomb lattice (3-regular).
import numpy as np, itertools
from fractions import Fraction
# --- build icosahedron faces ---
phi=(1+5**.5)/2
V=[]
for s1 in (1,-1):
    for s2 in (1,-1):
        V+= [(0,s1,s2*phi),(s1,s2*phi,0),(s2*phi,0,s1)]
V=np.array(V); E=set()
for i,j in itertools.combinations(range(12),2):
    if abs(np.linalg.norm(V[i]-V[j])-2)<1e-9: E.add((i,j))
F=[f for f in itertools.combinations(range(12),3) if all(tuple(sorted(p)) in E for p in itertools.combinations(f,2))]
assert len(F)==20
adj=[[k for k in range(20) if k!=h and len(set(F[h])&set(F[k]))==2] for h in range(20)]
assert all(len(a)==3 for a in adj)
# exact expected return time to node 0: hitting times h(v) to 0, E[T]=1+mean over neighbours h
# exact Gaussian elimination over Fractions: h(0)=0, h(v)=1+(1/3)sum h(u)
n=20; M=[[Fraction(0)]*(n+1) for _ in range(n)]
M[0][0]=Fraction(1)
for v in range(1,n):
    M[v][v]=Fraction(1); M[v][n]=Fraction(1)
    for u in adj[v]: M[v][u]-=Fraction(1,3)
for c in range(n):
    piv=next(r for r in range(c,n) if M[r][c]!=0); M[c],M[piv]=M[piv],M[c]
    M[c]=[e/M[c][c] for e in M[c]]
    for r in range(n):
        if r!=c and M[r][c]!=0: M[r]=[a-M[r][c]*b for a,b in zip(M[r],M[c])]
hv=[M[v][n] for v in range(n)]
ET=1+Fraction(1,3)*sum(hv[u] for u in adj[0]); print("soccer E[T]=",ET)
# exact P(two-step return) sanity: 1/3
# --- honeycomb: brick-wall coords; nbrs (x+-1,y) and (x,y+1) if (x+y) even else (x,y-1)
def nb(x,y): return [(x+1,y),(x-1,y),(x,y+1) if (x+y)%2==0 else (x,y-1)]
K=int(ET)
dist={(0,0):1}; first=[Fraction(0)]*(K+3)   # counts weighted later by 3^-n
for n in range(1,K+3):
    nd={}
    for (x,y),c in dist.items():
        for q in nb(x,y): nd[q]=nd.get(q,0)+c
    first[n]=Fraction(nd.pop((0,0),0),3**n); dist=nd
P_le=sum(first[:K+1]); p=1-P_le
print("P(T<=%d)="%K,P_le," p=P(T>%d)="%K,p," =",float(p))
print("first-return probs:",[str(f) for f in first[:K+1]])
# --- MC ---
def mc_honey(N=2_000_000,seed=11,steps=K):
    rng=np.random.default_rng(seed); x=np.zeros(N,np.int64); y=np.zeros(N,np.int64); alive=np.ones(N,bool)
    for n in range(steps):
        r=rng.integers(0,3,N); ev=((x+y)%2==0)
        dx=np.where(r==0,1,np.where(r==1,-1,0)); dy=np.where(r==2,np.where(ev,1,-1),0)
        x=np.where(alive,x+dx,x); y=np.where(alive,y+dy,y)
        alive&=~((x==0)&(y==0))
    return alive.mean(), np.sqrt(alive.mean()*(1-alive.mean())/N)
def mc_soccer(N=1_000_000,seed=5):
    rng=np.random.default_rng(seed); A=np.array(adj); pos=A[0][rng.integers(0,3,N)]; T=np.ones(N); alive=np.ones(N,bool)
    while alive.any():
        idx=np.nonzero(alive)[0]; pos[idx]=A[pos[idx],rng.integers(0,3,idx.size)]; T[idx]+=1; alive[idx]=pos[idx]!=0
    return T.mean(), T.std()/np.sqrt(N)
pm,ps=mc_honey(); print("MC honeycomb P(T>%d)=%.5f +- %.5f"%(K,pm,ps))
sm,ss=mc_soccer(); print("MC soccer E[T]=%.4f +- %.4f"%(sm,ss))
