import numpy as np, mpmath as mp, importlib.util
spec=importlib.util.spec_from_file_location("t","2024-08-tree-edge-triage.py")
def iterate(p,N):
    a=1.0
    for _ in range(N):
        b=(p*a)**2; a=1-(1-p*b)**2
    return a
def mcv(p,N,T,seed):
    rng=np.random.default_rng(seed); val=np.ones((T,2**N),bool)
    for d in range(N-1,-1,-1):
        lab=rng.random((T,2**(d+1)))<p
        ok=(val&lab).reshape(T,-1,2)
        val=ok.any(2) if d%2==0 else ok.all(2)
    return val[:,0].mean()
for p,N in [(0.96,10),(0.95,10),(0.96,14)]:
    T=1_000_000 if N==10 else 100000; tot=[]
    for s in range(1 if N==14 else 4):
        tot.append(mcv(p,N,T//(1 if N==14 else 4) if False else (T if N==14 else T//4),100+s))
    e=np.mean(tot); n=T if N==14 else T
    print(p,N,"MC %.5f +- %.5f  DP %.6f"%(e,np.sqrt(e*(1-e)/n),iterate(p,N//2)))
