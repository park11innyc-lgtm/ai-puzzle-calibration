import numpy as np
def outcomes(m,M):
    # returns dict choice->(P1, m-holder, M-holder) payoffs
    D=1-(1-m)**2*(1-M); H=(m/D,(1-m)*m/D,(1-m)**2*M/D)
    D=1-(1-m)*(1-M)**2; Mi=((1-m)*M/D,m/D,(1-m)*(1-M)*M/D)
    L=((1-m)*(1-M),m,(1-m)*M)
    return [H,Mi,L]
def p2pay(a,y):
    m,M=min(a,y),max(a,y)
    o=outcomes(m,M); vals=[t[0] for t in o]
    best=max(vals); ties=[i for i,v in enumerate(vals) if abs(v-best)<1e-12]
    res=[]
    for i in ties:
        t=o[i]; p2=t[1] if y<a else t[2]; p3=t[2] if y<a else t[1]
        res.append((p2,p3,i))
    return res
def best_p2(a,n=20001):
    ys=np.linspace(1e-6,1,n); best=None
    for y in ys:
        if abs(y-a)<1e-12: continue
        for p2,p3,i in p2pay(a,y):
            if best is None or p2>best[0]: best=(p2,p3,y,i)
    return best
for a in np.linspace(0.05,0.95,19):
    print(round(a,3),best_p2(a,4001))
