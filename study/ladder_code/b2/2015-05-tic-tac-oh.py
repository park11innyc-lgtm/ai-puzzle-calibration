from fractions import Fraction as F
from functools import lru_cache
import numpy as np
L=[(0,1,2),(3,4,5),(6,7,8),(0,3,6),(1,4,7),(2,5,8),(0,4,8),(2,4,6)]
def win(b,p): return any(all(b[i]==p for i in l) for l in L)
@lru_cache(None)
def V(b):  # X to move, returns max P(X wins)
    best=F(0); bm=None
    for m in range(9):
        if b[m]=='.':
            nb=b[:m]+'X'+b[m+1:]
            if win(nb,'X'): v=F(1)
            elif '.' not in nb: v=F(0)
            else:
                es=[i for i in range(9) if nb[i]=='.']; v=F(0)
                for e in es:
                    ob=nb[:e]+'O'+nb[e+1:]
                    if win(ob,'O') or '.' not in ob: continue
                    v+=V(ob)/len(es)
            if v>best: best,bm=v,m
    return best
def bestmove(b):
    return max((m for m in range(9) if b[m]=='.'), key=lambda m: Vm(b,m))
def Vm(b,m):
    nb=b[:m]+'X'+b[m+1:]
    if win(nb,'X'): return F(1)
    if '.' not in nb: return F(0)
    es=[i for i in range(9) if nb[i]=='.']
    return sum((V(nb[:e]+'O'+nb[e+1:]) if not(win(nb[:e]+'O'+nb[e+1:],'O') or '.' not in nb[:e]+'O'+nb[e+1:]) else F(0)) for e in es)/len(es)
ex=V('.'*9); print('EXACT',ex,float(ex))
# MC: play optimal policy vs random
rng=np.random.default_rng(12345); N=1_000_000; w=0
pol={}
for t in range(N):
    b='.'*9
    while True:
        if b not in pol: pol[b]=bestmove(b)
        m=pol[b]; b=b[:m]+'X'+b[m+1:]
        if win(b,'X'): w+=1; break
        es=[i for i in range(9) if b[i]=='.']
        if not es: break
        e=es[rng.integers(len(es))]; b=b[:e]+'O'+b[e+1:]
        if win(b,'O'): break
p=w/N; print('MC',p,'+-',(p*(1-p)/N)**.5, 'cand 191/192=',191/192)
